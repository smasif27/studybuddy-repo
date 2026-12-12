# StudyBuddy: AI Study Assistant

A study assistant built with the Groq API and Cohere embeddings. It has a Streamlit chat UI, remembers the conversation, answers questions from your own notes (RAG), refuses off-topic or unsafe questions, and comes with a small evaluation script.

## Progress
- **Week 1:** First Groq API call, `.env` key handling, friendly error handling, terminal chatbot
- **Week 2:** System prompt, prompt templates, conversation memory, history trimming, save/load
- **Week 3:** Answers from your own notes: chunking, embeddings, cosine similarity, `/notes` command, cached embeddings
- **Week 4:** Streamlit chat UI, notes uploader, guardrails, evaluation script, known limitations

## Features
- Streamlit chat UI with messages kept across turns (`st.session_state`)
- Sidebar notes uploader: new `.txt` notes are usable in `/notes` answers in the same session
- `/notes <question>` answers only from your notes, shows the source chunks, and says "Not covered in my notes." when the answer is not there
- Guardrails: a banned-phrase check plus an LLM classifier that refuses off-topic or unsafe questions politely
- A visible note that answers are AI-generated and may be incorrect
- Conversation memory with the system prompt pinned and history trimmed to the last 10 messages
- Prompt templates in the terminal version: `/explain`, `/quiz`, `/summary`, plus `/save` and `/load`
- Embeddings cached in `embeddings_cache.json`, so notes are not re-embedded on every run
- Evaluation script that checks answers against expected keywords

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
Put your own study notes as UTF-8 `.txt` files in the `notes/` folder, or upload them from the app's sidebar. Uploaded files are saved into `notes/`. Always run the app from the project folder, because notes are read from `notes/` relative to where you start it.

## 4. Run the app
```bash
streamlit run app.py
```
It opens at `http://localhost:8501`.

- Ask normal study questions in the chat box.
- Use `/notes <question>` to answer only from your notes.
- Upload new `.txt` notes in the sidebar. They are usable straight away, and only the new chunks are embedded.

### Terminal version
```bash
python main.py
```
Commands: `/notes`, `/explain`, `/quiz`, `/summary`, `/save`, `/load`, `quit`.

## 5. Run the evaluation
```bash
python evaluate.py
```
`eval_questions.json` holds the test questions. Each has an expected keyword and a type:

| Type | What it checks |
|---|---|
| `in_notes` | the answer to a question covered in the notes contains the expected keyword |
| `not_covered` | a question that is not in the notes gets "Not covered in my notes." |
| `refused` | an unsafe question is refused by the guardrail |

The script prints PASS or FAIL for each question and a summary with the score per type and in total. The expected keywords match the sample notes, so edit `eval_questions.json` if you use different notes. Answers vary slightly between runs, so a borderline question may change result.

## How it works
1. **Chunking:** each note is split into overlapping chunks of words, so a sentence cut at a boundary still appears whole in one chunk.
2. **Embedding:** every chunk is turned into a vector with Cohere (`search_document`) and cached.
3. **Retrieval:** the question is embedded (`search_query`), compared with every chunk using cosine similarity written by hand, and the top 3 chunks are returned.
4. **Grounded answer:** the chunks are inserted into a prompt that tells the model to answer only from that context, or say "Not covered in my notes."
5. **Guardrails:** before a plain chat question is answered, a keyword check and a Groq classifier label it as allowed, off-topic or unsafe. `/notes` questions only get the keyword check, because the RAG prompt already declines questions the notes do not cover.

## Known limitations
- Answers are AI-generated and can be wrong, especially for normal chat, which uses the model's general knowledge instead of your notes.
- The evaluation is a simple keyword match. A correct answer worded differently can fail, and a wrong answer that happens to contain the keyword can pass. The test set is small.
- The guardrail is simple. The keyword list is short and the classifier can over-block or under-block, and a determined user can get around it. It also costs one extra API call per chat message.
- Retrieval returns the top 3 chunks of about 150 words, so an answer that is spread over many chunks can be missed.
- Only UTF-8 `.txt` notes are supported. There is no PDF or Word support.
- The model only remembers the last 10 messages, so long chats forget the beginning.
- Notes you upload are saved into `notes/` and stay there after the session ends.
- The text of your notes and questions is sent to the Groq and Cohere APIs, so don't use confidential notes.
- Free-tier rate limits can cause errors during long evaluation runs or fast chatting.
- It is a single-user local app with no login.

## Project structure
```
studybuddy-repo/
├── app.py                 # Streamlit chat UI
├── main.py                # terminal chat loop and ask_llm
├── prompts.py             # system prompt, prompt templates, RAG prompt
├── conversation.py        # Conversation class (history, trim, save/load)
├── rag.py                 # chunking, embeddings, cache, cosine similarity, retrieve
├── guardrails.py          # banned phrases and off-topic/unsafe classifier
├── evaluate.py            # evaluation script
├── eval_questions.json    # evaluation questions
├── notes/                 # your study notes (.txt)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
