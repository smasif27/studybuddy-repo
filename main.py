import os
import time
from dotenv import load_dotenv
from groq import Groq, APIConnectionError, AuthenticationError, RateLimitError

load_dotenv()

Groq_api_key = os.getenv("GROQ_API_KEY")
Groq_model = os.getenv("GROQ_MODEL")

if not Groq_model:
    raise ValueError("Groq model is missing in .env")

if not Groq_api_key:
    raise ValueError("Groq api key is missing in .env")


client = Groq(api_key=Groq_api_key)


def ask_llm(prompt: str, subject: str = "general topics"):

    response = (
        client.chat.completions.create(
            model=Groq_model,
            messages=[
                {
                    "role": "system",
                    "content": f"You are a helpful study assistant for a college student. Focus on {subject}."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7
        )
    )

    return response.choices[0].message.content


if __name__ == "__main__":

    subject = input("Pick a subject (e.g. DBMS, Python): ").strip() or "general topics"
    print(f"Subject: {subject}")
    print("Enter quit to exit.")

    try:
        while True:
            question = input("Ask a question : ").strip()

            if not question:
                print("Enter something...")
                continue

            if question.lower() == "quit":
                print("Thank you\n")
                break

            try:
                answer = ask_llm(question, subject)
                print("AI : ", answer)

            except AuthenticationError:
                print("Error: Your API key looks invalid. Check your .env file.")
            except APIConnectionError:
                print("Error: Could not reach the server. Check your internet connection.")
            except RateLimitError:
                print("Error: Rate limit hit. Wait a moment and try again.")
            except Exception as e:
                print("Something went wrong:", e)

            time.sleep(1)

    except (KeyboardInterrupt, EOFError):
        print("\nThank you")
