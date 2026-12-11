# StudyBuddy: AI Study Assistant

A terminal study chatbot built with the Groq API. It remembers the conversation, uses a proper system prompt, has reusable prompt templates, and can answer questions from your own study notes using a simple RAG pipeline (chunking, Cohere embeddings, cosine similarity).

## Progress
- **Week 1:** First Groq API call, `.env` key handling, friendly error handling, terminal chatbot
- **Week 2:** System prompt, prompt templates, conversation memory, history trimming, save/load
- **Week 3:** Answers from your own notes: chunking, embeddings, cosine similarity, `/notes` command, cached embeddings

## Features
- Free-tier LLM API call from Python (Groq)
- API keys kept out of code using `.env` and `python-dotenv`
- Friendly error messages for invalid key, no internet, and rate limits
- Conversation memory: the full message history is sent with every request
- System prompt kept in `prompts.py` and sent once per conversation
- Prompt templates: `/explain`, `/quiz`, `/summary`
- History trimmed to the last 10 messages (system prompt stays pinned)
- `/save` and `/load` to resume a conversation later
- `/notes <question>` answers only from your own notes, and says "Not covered in my notes." when the answer is not there
- Source chunks shown under each `/notes` answer
- Embeddings cached in `embeddings_cache.json`, so notes are not re-embedded on every run

## 1. Get free API keys
**Groq (chat model)**
1. Go to https://console.groq.com and sign up.
2. Open **API Keys** and click **Create API Key** (it starts with `gsk_`).
3. Pick a model name from https://console.groq.com/docs/models

**Cohere (embeddings)**
1. Go to https://dashboard.cohere.com/api-keys and sign up.
2. Create a free trial key.
3. This project uses the `embed-v5.0-pro` model. Check Cohere's docs if the model name changes.

Free tiers are rate-limited, so avoid sending many requests quickly.

## 2. Setup
```bash
git clone https://github.com/smasif27/studybuddy-repo.git
cd studybuddy-repo
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your values:
```
GROQ_API_KEY=gsk_your_real_key
GROQ_MODEL=your_model_name
COHERE_API_KEY=your_cohere_key
COHERE_EMBED_MODEL=embed-v5.0-pro
```
Never commit `.env`.

## 3. Add your notes
Put your own study notes as `.txt` files in the `notes/` folder. The repo includes sample notes so you can try the app straight away.

## 4. Run
```bash
python main.py
```
The first `/notes` question embeds your notes and saves the vectors to `embeddings_cache.json`. Later runs reuse the cache. If you edit a note, only the changed chunks are re-embedded.

## Commands
| Command | What it does |
|---|---|
| `/notes <question>` | Answers only from your notes and shows the source chunks |
| `/explain <topic>` | Explains a concept with a definition, explanation and example |
| `/quiz <topic>` | Creates a 3-question multiple-choice quiz |
| `/summary <topic>` | Gives a 5-point revision summary |
| `/save` | Saves the conversation to `conversation.json` |
| `/load` | Loads the saved conversation |
| `quit` | Exits the app |

Plain text is treated as normal chat. Follow-ups like "explain that more simply" work because the model sees the earlier messages.

## Example
```
Ask a question : /notes What is normalization?
AI : Normalization is the process of organizing tables to reduce redundancy ...

Sources used:
  [1] dbms.txt (score 0.45): ...
Ask a question : /notes Who won the 2011 cricket world cup?
AI : Not covered in my notes.
```

## How the notes search (RAG) works
1. **Chunking:** each note file is split into overlapping chunks of words (`chunk_text`), so a sentence cut at a boundary still appears whole in one chunk.
2. **Embedding:** every chunk is turned into a vector with Cohere (`input_type="search_document"`) and cached.
3. **Retrieval:** the question is embedded with `input_type="search_query"`, compared with every chunk using cosine similarity (written by hand), and the top 3 chunks are returned.
4. **Grounded answer:** the chunks are inserted into a prompt that tells the model to answer only from that context, or say "Not covered in my notes."

## Project structure
```
studybuddy-repo/
├── main.py            # chat loop and commands
├── prompts.py         # system prompt, prompt templates, RAG prompt
├── conversation.py    # Conversation class (history, trim, save/load)
├── rag.py             # chunking, embeddings, cache, cosine similarity, retrieve
├── notes/             # your study notes (.txt)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```