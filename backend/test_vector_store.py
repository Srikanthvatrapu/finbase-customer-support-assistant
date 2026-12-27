
from app.services.pdf_service import extract_pdf_pages
from app.services.chunk_service import create_document_chunks
from app.services.vector_store_service import (
    create_vector_store,
    search_documents
)


def build_finbase_database():
    """Extract PDFs, create chunks, and build the vector database."""

    print("\n========== BUILDING FINBASE VECTOR DATABASE ==========\n")

    # Step 1: Extract PDF pages
    pages = extract_pdf_pages()

    if not pages:
        print("ERROR: No PDF pages were extracted.")
        return False

    print(f"\nTotal non-empty pages: {len(pages)}")

    # Step 2: Create chunks
    chunks = create_document_chunks(pages)

    if not chunks:
        print("ERROR: No document chunks were generated.")
        return False

    print(f"\nTotal chunks: {len(chunks)}")

    # Step 3: Store chunks and embeddings
    print("\nStoring chunks in ChromaDB...")

    create_vector_store(chunks)

    print("\nVector database created successfully!")
    print(f"Total records stored: {len(chunks)}")

    return True


def test_retrieval_quality():
    """Test semantic retrieval across all financial categories."""

    print("\n========== RETRIEVAL QUALITY TEST ==========")

    test_questions = [
        "What is a fixed deposit?",
        "How does UPI payment work?",
        "What happens when a credit card payment is overdue?",
        "What documents are required to open a savings account?",
        "What are the eligibility criteria for a personal loan?",
        "What is the KYC verification process?",
        "Does FinBase provide home loan services?"
    ]

    for question in test_questions:

        print("\n" + "=" * 70)
        print(f"Question: {question}")
        print("=" * 70)

        try:
            results = search_documents(question, top_k=3)

            if not results:
                print("No search results found.")
                continue

            for index, result in enumerate(results, start=1):

                metadata = result.get("metadata", {})

                print(f"\nResult {index}")
                print("-" * 50)

                print(f"Source: {metadata.get('source', 'Unknown')}")
                print(f"Page: {metadata.get('page', 'Unknown')}")
                print(f"Section: {metadata.get('section', 'Unknown')}")
                print(f"Distance: {result.get('distance', 'Unknown')}")

                text = result.get("text", "")

                print(f"Text: {text[:400]}")

        except Exception as error:
            print(f"Retrieval error: {error}")


def main():
    """Run the complete vector database test."""

    success = build_finbase_database()

    if not success:
        print("\nDatabase construction failed.")
        return

    test_retrieval_quality()

    print("\n========== ALL TESTS COMPLETED ==========")


if __name__ == "__main__":
    main()
