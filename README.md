# StudyBuddy: AI Study Assistant (Week 1)

A simple terminal chatbot that answers study questions using the Groq API.

## Features
- Free-tier LLM API call from Python (Groq)
- API key kept out of code using `.env` and `python-dotenv`
- Friendly error messages for invalid key, no internet, and rate limits
- Pick a subject at startup so answers stay on-topic
- Type `quit` (or press Ctrl+C) to exit cleanly

## 1. Get a free Groq API key
1. Go to https://console.groq.com and sign up.
2. Open **API Keys** and click **Create API Key**.
3. Copy the key (it starts with `gsk_`).
4. Pick a model name from https://console.groq.com/docs/models

Free tier is rate-limited, so avoid sending many requests quickly.

## 2. Setup
```bash
git clone <your-repo-url>
cd studybuddy-week1
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your values:
```
GROQ_API_KEY=gsk_your_real_key
GROQ_MODEL=your_model_name
```
Never commit `.env`.

## 3. Run
```bash
python main.py
```

## Example
```
Pick a subject (e.g. DBMS, Python): DBMS
Ask a question : What is normalization?
AI : ...
Ask a question : quit
Thank you
```

## Project structure
```
studybuddy-week1/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
