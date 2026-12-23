
from ecowatch.assistant import ask_ecowatch


def main():
    print("\n===== ECOWATCH AI ASSISTANT =====")
    print("Type 'exit' to quit.")

    while True:
        question = input("\nYou: ")

        if question.lower() == "exit":
            break

        try:
            answer = ask_ecowatch(question)
            print("\nEcoWatch:", answer)

        except Exception as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()
