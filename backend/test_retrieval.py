
from app.services.vector_store_service import search_documents


TEST_QUESTIONS = [
    "What is a fixed deposit?",
    "How does UPI payment work?",
    "What happens when a credit card payment is overdue?",
    "What documents are required to open a savings account?",
    "What are the eligibility criteria for a personal loan?",
    "What is the KYC verification process?",
    "Does FinBase provide home loan services?",
    "What is the weather today?",
]


def main():

    print("\n========== FINBASE RETRIEVAL TEST ==========")

    for question in TEST_QUESTIONS:

        print("\n" + "=" * 70)
        print("Question:", question)
        print("=" * 70)

        results = search_documents(
            question,
            top_k=3
        )

        if not results:
            print("No retrieval results.")
            continue

        for index, result in enumerate(results, start=1):

            metadata = result["metadata"]

            print(f"\nResult {index}")
            print("Source:", metadata.get("source"))
            print("Page:", metadata.get("page"))
            print("Section:", metadata.get("section"))
            print("Distance:", result.get("distance"))
            print("Relevance:", result.get("relevance_score"))
            print("Text:", result["text"][:350])


if __name__ == "__main__":
    main()
