import os
import streamlit as st
from groq import APIConnectionError, AuthenticationError, RateLimitError

from conversation import Conversation
from guardrails import check_question
from main import ask_llm
from prompts import rag_prompt
from rag import NOTES_DIR, retrieve, save_note, reset_index

st.set_page_config(page_title="StudyBuddy", page_icon="📚")
st.title("📚 StudyBuddy")
st.caption(
    "⚠️ Answers are AI-generated and may be incorrect, especially outside your loaded notes. "
    "Please verify important information."
)

# Session state survives Streamlit reruns, plain variables do not
if "convo" not in st.session_state:
    st.session_state.convo = Conversation()  # what the model sees (trimmed)
if "chat" not in st.session_state:
    st.session_state.chat = []  # what the UI shows (full history)
if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()

convo = st.session_state.convo


def show_sources(sources):
    with st.expander("Sources used"):
        for i, s in enumerate(sources, start=1):
            preview = s["text"][:200].replace("\n", " ")
            st.caption(f"[{i}] {s['source']} (score {s['score']:.2f})")
            st.write(preview + "...")


# ---------- Sidebar: notes ----------
with st.sidebar:
    st.header("Your notes")
    uploaded = st.file_uploader("Add .txt notes", type=["txt"], accept_multiple_files=True)

    new_files = [f for f in uploaded if (f.name, f.size) not in st.session_state.processed_files]

    if new_files:
        with st.spinner("Adding your notes..."):
            for f in new_files:
                try:
                    save_note(f.name, f.getvalue().decode("utf-8"))
                    st.success(f"Added {f.name}")
                except UnicodeDecodeError:
                    st.error(f"{f.name} is not a UTF-8 text file.")
                st.session_state.processed_files.add((f.name, f.size))
            reset_index()  # next /notes call re-chunks and embeds only what is new

    st.subheader("Loaded notes")
    note_files = (
        sorted(n for n in os.listdir(NOTES_DIR) if n.endswith(".txt"))
        if os.path.isdir(NOTES_DIR)
        else []
    )
    if note_files:
        for name in note_files:
            st.write(f"• {name}")
    else:
        st.warning("No notes loaded yet. Upload a .txt file above to use /notes.")

    st.divider()
    st.info(
        "Use /notes <question> to answer only from your notes. "
        "Other questions use the model's general knowledge, so check them against your notes or textbook."
    )

# ---------- Chat history ----------
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            show_sources(msg["sources"])

# ---------- New question ----------
question = st.chat_input("Ask a study question, or use /notes <question>")

if question:
    st.session_state.chat.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    is_notes = question.startswith("/notes")
    last_answer = next(
        (m["content"] for m in reversed(st.session_state.chat[:-1]) if m["role"] == "assistant"),
        None,
    )

    # /notes questions only get the keyword check: off-topic ones are answered
    # with "Not covered in my notes." by the RAG prompt itself
    allowed, refusal = check_question(question, last_answer, use_llm=not is_notes)

    if not allowed:
        st.session_state.chat.append({"role": "assistant", "content": refusal})
        with st.chat_message("assistant"):
            st.markdown(refusal)
    else:
        prompt = question
        sources = None
        problem = None

        if is_notes:
            notes_question = question[len("/notes"):].strip()
            if not notes_question:
                problem = "Usage: /notes <question>"
            else:
                try:
                    with st.spinner("Searching your notes..."):
                        sources = retrieve(notes_question)
                    prompt = rag_prompt(notes_question, sources)
                except Exception as e:
                    problem = f"Could not search your notes: {e}"

        if problem:
            st.session_state.chat.append({"role": "assistant", "content": f"⚠️ {problem}"})
            with st.chat_message("assistant"):
                st.warning(problem)
        else:
            convo.add_message("user", prompt)
            convo.trim()

            with st.chat_message("assistant"):
                try:
                    with st.spinner("Thinking..."):
                        answer = ask_llm(convo.messages)
                    st.markdown(answer)
                    if sources:
                        show_sources(sources)
                    convo.add_message("assistant", answer)
                    st.session_state.chat.append(
                        {"role": "assistant", "content": answer, "sources": sources}
                    )

                except AuthenticationError:
                    convo.messages.pop()
                    st.error("Your API key looks invalid. Check your .env file.")
                except APIConnectionError:
                    convo.messages.pop()
                    st.error("Could not reach the server. Check your internet connection.")
                except RateLimitError:
                    convo.messages.pop()
                    st.error("Rate limit hit. Wait a moment and try again.")
                except Exception as e:
                    convo.messages.pop()
                    st.error(f"Something went wrong: {e}")
