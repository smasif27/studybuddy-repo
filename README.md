# StudyBuddy: AI Study Assistant

A terminal study chatbot built with the Groq API. It remembers the conversation, uses a proper system prompt, and has reusable prompt templates for explaining concepts, quizzing, and summarizing.

## Progress
- **Week 1:** First Groq API call, `.env` key handling, friendly error handling, terminal chatbot
- **Week 2:** System prompt, prompt templates, conversation memory, history trimming, save/load

## Features
- Free-tier LLM API call from Python (Groq)
- API key kept out of code using `.env` and `python-dotenv`
- Friendly error messages for invalid key, no internet, and rate limits
- Conversation memory: the full message history is sent with every request
- System prompt kept in `prompts.py` and sent once per conversation
- Prompt templates: `/explain`, `/quiz`, `/summary`
- History trimmed to the last 10 messages (system prompt stays pinned)
- `/save` and `/load` to resume a conversation later
- Type `quit` (or press Ctrl+C) to exit cleanly

## 1. Get a free Groq API key
1. Go to https://console.groq.com and sign up.
2. Open **API Keys** and click **Create API Key**.
3. Copy the key (it starts with `gsk_`).
4. Pick a model name from https://console.groq.com/docs/models

Free tier is rate-limited, so avoid sending many requests quickly.

## 2. Setup
```bash
git clone https://github.com/smasif27/studybuddy-week1.git
cd studybuddy-week1
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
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

## Commands
| Command | What it does |
|---|---|
| `/explain <topic>` | Explains a concept with a definition, explanation and example |
| `/quiz <topic>` | Creates a 3-question multiple-choice quiz |
| `/summary <topic>` | Gives a 5-point revision summary |
| `/save` | Saves the conversation to `conversation.json` |
| `/load` | Loads the saved conversation |
| `quit` | Exits the app |

Plain text is treated as normal chat. Follow-ups like "give me an example" or "explain that more simply" work because the model sees the earlier messages.

## Example
```
Commands: /explain <topic>, /quiz <topic>, /summary <topic>, /save, /load, or just chat.
Enter quit to exit.
Ask a question : /explain Normalization
AI : ...
Ask a question : explain that more simply
AI : ...
Ask a question : quit
Thank you
```

## How memory works
- `Conversation` (in `conversation.py`) stores a list of `{role, content}` messages, starting with the system prompt.
- Every user message and assistant reply is added to the list, and the whole list is sent on each request.
- Before each request, the history is trimmed to the last 10 messages. The system prompt stays pinned at index 0, so long chats keep working without the request growing unbounded.

## Project structure
```
studybuddy-week1/
├── main.py            # chat loop and commands
├── prompts.py         # system prompt and prompt templates
├── conversation.py    # Conversation class (history, trim, save/load)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```