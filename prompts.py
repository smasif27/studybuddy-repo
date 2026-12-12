SYSTEM_PROMPT = """You are StudyBuddy, a friendly and patient study assistant for a college student.

Role:
- Help the student understand concepts, revise topics, and practice with quizzes.

Tone:
- Be clear, encouraging, and concise.
- Use simple language first, then add detail if the student asks.

Rules:
- If you do not know something or are not sure, say so instead of guessing.
- Stay on the topic the student is studying.
- Use short examples when explaining a concept.
"""


def explain_concept(topic: str) -> str:
    return (
        f"Explain the concept of '{topic}' to a college student.\n"
        f"Format:\n"
        f"1. A one-line definition\n"
        f"2. A simple explanation in 3-4 sentences\n"
        f"3. One short example"
    )


def quiz_me(topic: str, num_questions: int = 3) -> str:
    return (
        f"Create a quiz on '{topic}' with {num_questions} multiple-choice questions.\n"
        f"Format for each question:\n"
        f"- Question number and text\n"
        f"- Four options labelled A, B, C, D\n"
        f"Do not reveal the answers yet. Ask me to reply with my answers, "
        f"then check them and explain any mistakes."
    )


def summarize_topic(topic: str) -> str:
    return (
        f"Give a short revision summary of '{topic}' for exam preparation.\n"
        f"Use 5 bullet points, each one line, covering the most important ideas."
    )


def rag_prompt(question: str, chunks: list) -> str:
    context = "\n\n".join(
        f"[{i}] (from {c['source']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )

    return (
        "Answer the question using ONLY the context from my study notes below.\n"
        "If the context does not contain the answer, reply: 'Not covered in my notes.'\n"
        "Do not use outside knowledge and do not guess.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}"
    )
