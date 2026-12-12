import os
import glob
import json
import math
import time
import hashlib

import cohere
from dotenv import load_dotenv

load_dotenv()

Cohere_api_key = os.getenv("COHERE_API_KEY")
Cohere_model = os.getenv("COHERE_EMBED_MODEL")

if not Cohere_api_key:
    raise ValueError("Cohere api key is missing in .env")

if not Cohere_model:
    raise ValueError("Cohere embed model is missing in .env")

co = cohere.ClientV2(api_key=Cohere_api_key)

NOTES_DIR = "notes"
CACHE_FILE = "embeddings_cache.json"


# ---------- Chunking ----------
def chunk_text(text: str, size: int = 500, overlap: int = 50):
    """Split text into overlapping chunks of `size` words."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")

    words = text.split()
    step = size - overlap
    chunks = []

    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break

    return chunks


def load_chunks(notes_dir: str = NOTES_DIR, size: int = 150, overlap: int = 30):
    """Read every .txt file in notes/ and return a list of chunks with their source file."""
    all_chunks = []

    for path in sorted(glob.glob(os.path.join(notes_dir, "*.txt"))):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()

        for chunk in chunk_text(text, size, overlap):
            all_chunks.append({"source": os.path.basename(path), "text": chunk})

    return all_chunks


# ---------- Embeddings ----------
def embed(text: str, input_type: str = "search_document"):
    """Return the embedding vector (a list of floats) for one piece of text."""
    response = co.embed(
        inputs=[{"content": [{"type": "text", "text": text}]}],
        model=Cohere_model,
        input_type=input_type,
        embedding_types=["float"],
        output_dimension=1024,
    )
    return response.embeddings.float[0]


def embed_many(texts: list, input_type: str = "search_document", batch_size: int = 48):
    """Embed many texts in batches (fewer API calls than embedding one by one)."""
    vectors = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        response = co.embed(
            inputs=[{"content": [{"type": "text", "text": t}]} for t in batch],
            model=Cohere_model,
            input_type=input_type,
            embedding_types=["float"],
            output_dimension=1024,
        )
        vectors.extend(response.embeddings.float)
        time.sleep(1)

    return vectors


# ---------- Cache ----------
def chunk_key(text: str) -> str:
    """A hash of the model name + chunk text, so editing a note or changing the model triggers a re-embed."""
    return hashlib.sha256(f"{Cohere_model}:{text}".encode("utf-8")).hexdigest()


def load_cache() -> dict:
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_cache(cache: dict):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f)


def build_index():
    """Return every chunk with its vector. Only chunks missing from the cache are embedded."""
    chunks = load_chunks()
    cache = load_cache()

    missing = [c for c in chunks if chunk_key(c["text"]) not in cache]

    if missing:
        vectors = embed_many([c["text"] for c in missing])
        for c, v in zip(missing, vectors):
            cache[chunk_key(c["text"])] = v
        save_cache(cache)

    print(f"Index ready: {len(chunks)} chunks ({len(missing)} newly embedded, {len(chunks) - len(missing)} from cache)")

    return [
        {"source": c["source"], "text": c["text"], "vector": cache[chunk_key(c["text"])]}
        for c in chunks
    ]


# ---------- Similarity and retrieval ----------
def cosine_similarity(a: list, b: list) -> float:
    """Cosine of the angle between two vectors: 1 = same direction, 0 = unrelated, -1 = opposite."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot / (norm_a * norm_b)


_INDEX = None


def get_index():
    """Build the index once per run and reuse it."""
    global _INDEX
    if _INDEX is None:
        _INDEX = build_index()
    return _INDEX


def reset_index():
    """Forget the in-memory index so the next get_index() re-reads notes/ (the cache keeps old vectors)."""
    global _INDEX
    _INDEX = None


def retrieve(question: str, top_k: int = 3):
    """Return the top_k chunks most similar to the question."""
    index = get_index()

    if not index:
        raise ValueError(
            f"No notes found. Add .txt files to the '{NOTES_DIR}' folder "
            f"(run the app from the project folder)."
        )

    q_vec = embed(question, input_type="search_query")

    scored = [(cosine_similarity(q_vec, item["vector"]), item) for item in index]
    scored.sort(key=lambda pair: pair[0], reverse=True)

    return [
        {"score": score, "source": item["source"], "text": item["text"]}
        for score, item in scored[:top_k]
    ]


def save_note(filename: str, text: str):
    """Save an uploaded note into notes/ (overwrites a file with the same name)."""
    os.makedirs(NOTES_DIR, exist_ok=True)
    name = os.path.basename(filename)
    if not name.lower().endswith(".txt"):
        raise ValueError("Only .txt files are supported")
    with open(os.path.join(NOTES_DIR, name), "w", encoding="utf-8") as f:
        f.write(text)
