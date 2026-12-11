import os
import time
from dotenv import load_dotenv
from groq import Groq, APIConnectionError, AuthenticationError, RateLimitError
from conversation import Conversation
from prompts import explain_concept,quiz_me,summarize_topic
from prompts import explain_concept, quiz_me, summarize_topic, rag_prompt
from rag import retrieve

load_dotenv()

Groq_api_key = os.getenv("GROQ_API_KEY")
Groq_model = os.getenv("GROQ_MODEL")
cohere_api_key=os.getenv("COHERE_API_KEY")

if not Groq_model:
    raise ValueError("Groq model is missing in .env")

if not Groq_api_key:
    raise ValueError("Groq api key is missing in .env")

if not cohere_api_key:
    raise ValueError("Cohere api key is missing in .env")


client = Groq(api_key=Groq_api_key)




def ask_llm(messages:list):

    response = (
        client.chat.completions.create(
            model=Groq_model,
            messages=messages,
            temperature=0.7
        )
    )

    return response.choices[0].message.content


if __name__ == "__main__":

    convo=Conversation()
    print("Commands: /explain <topic>, /quiz <topic>, /summary <topic>, /notes <question>, /save, /load, or just chat.")
    print("Enter quit to exit.")

    try:
        while True:
            question = input("Ask a question : ").strip()

            if not question:
                print("Enter something...")
                continue

            if question.lower() == "quit":
                print("Thank you")
                break

            if question.lower() == "/save":
                convo.save()
                print("Conversation saved to conversation.json")
                continue

            if question.lower() == "/load":
                try:
                    convo.load()
                    print(f"Loaded {len(convo.messages) - 1} messages from conversation.json")
                except FileNotFoundError:
                    print("No saved conversation found. Use /save first.")
                except ValueError:
                    print("The saved file is invalid.")
                continue

            sources = None

            if question.startswith("/explain"):
                topic=question[len("/explain"):].strip()
                if not topic:
                    print("Usage: /explain <topic> ")
                    continue
                prompt=explain_concept(topic)
            elif question.startswith("/quiz"):
                topic=question[len("/explain"):].strip()
                if not topic:
                    print("Usage: /quiz <topic> ")
                    continue
                prompt=quiz_me(topic)
            elif question.startswith("/summary"):
                topic=question[len("/explain"):].strip()
                if not topic:
                    print("Usage: /summary <topic> ")
                    continue
                prompt=summarize_topic(topic)
            elif question.startswith("/notes"):
                notes_question = question[len("/notes"):].strip()
                if not notes_question:
                    print("Usage: /notes <question>")
                    continue
                try:
                    chunks = retrieve(notes_question)
                except Exception as e:
                    print("Could not search your notes:", e)
                    continue

                sources = chunks
                prompt = rag_prompt(notes_question, chunks)
            else:
                prompt=question

            convo.add_message("user",prompt)
            convo.trim()

            try:
                answer = ask_llm(convo.messages)
                convo.add_message("assistant",answer)
                print("AI : ", answer)

                if sources:
                    print("\nSources used:")
                    for i, s in enumerate(sources, start=1):
                        preview = s["text"][:100].replace("\n", " ")
                        print(f"  [{i}] {s['source']} (score {s['score']:.2f}): {preview}...")

            except AuthenticationError:
                convo.messages.pop()
                print("Error: Your API key looks invalid. Check your .env file.")
            except APIConnectionError:
                convo.messages.pop()
                print("Error: Could not reach the server. Check your internet connection.")
            except RateLimitError:
                convo.messages.pop()
                print("Error: Rate limit hit. Wait a moment and try again.")
            except Exception as e:
                convo.messages.pop()
                print("Something went wrong:", e)

            time.sleep(1)

    except (KeyboardInterrupt, EOFError):
        print("\nThank you")
