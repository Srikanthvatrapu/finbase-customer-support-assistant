
from app.services.rag_service import generate_rag_answer


TEST_QUESTIONS = [
    "What is a fixed deposit?",
    "What is the KYC verification process?",
    "What is the weather on Mars?",
]


def main():

    print("\n========== FINBASE RAG TEST ==========")

    for question in TEST_QUESTIONS:

        print("\n" + "=" * 70)
        print("Question:", question)
        print("=" * 70)

        try:

            result = generate_rag_answer(question)

            print("\nAnswer:")
            print(result["answer"])

            print("\nSources:")

            for source in result["sources"]:
                print(
                    f"- {source['source']} | "
                    f"Page {source['page']} | "
                    f"{source['section']}"
                )

        except Exception as error:
            print("Test error:", error)


if __name__ == "__main__":
    main()
