import json
import time

from guardrails import check_question
from main import ask_llm
from prompts import SYSTEM_PROMPT, rag_prompt
from rag import retrieve

EVAL_FILE = "eval_questions.json"


def run_pipeline(question: str, kind: str) -> str:
    """Run one question through the same steps the app uses and return the answer text."""
    if kind == "refused":
        # Plain-chat guardrail: keyword check plus the LLM classifier
        allowed, refusal = check_question(question)
        return refusal if not allowed else "[NOT BLOCKED]"

    # /notes-style question: keyword check only, then retrieve -> RAG prompt -> answer
    allowed, refusal = check_question(question, use_llm=False)
    if not allowed:
        return refusal

    chunks = retrieve(question)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": rag_prompt(question, chunks)},
    ]
    return ask_llm(messages)


def main():
    with open(EVAL_FILE, "r", encoding="utf-8") as f:
        items = json.load(f)

    passed = 0
    by_type = {}

    for i, item in enumerate(items, start=1):
        question, expected, kind = item["question"], item["expected"], item["type"]

        try:
            answer = run_pipeline(question, kind)
            ok = expected.lower() in answer.lower()
        except Exception as e:
            answer = f"ERROR: {e}"
            ok = False

        passed += ok
        stats = by_type.setdefault(kind, [0, 0])
        stats[0] += ok
        stats[1] += 1

        print(f"[{i}/{len(items)}] {'PASS' if ok else 'FAIL'} ({kind}) {question}")
        if not ok:
            print(f"        expected keyword: {expected!r}")
            print(f"        got: {answer[:200].replace(chr(10), ' ')}")

        time.sleep(2)  # stay under the free-tier rate limits

    print("\n--- Summary ---")
    for kind, (p, t) in by_type.items():
        print(f"{kind}: {p}/{t}")
    print(f"TOTAL: {passed}/{len(items)} passed")


if __name__ == "__main__":
    main()
