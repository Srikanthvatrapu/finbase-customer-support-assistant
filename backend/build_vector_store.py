
from app.services.pdf_service import extract_pdf_pages
from app.services.chunk_service import create_document_chunks
from app.services.vector_store_service import create_vector_store


def main():

    print("\n========== FINBASE DATABASE BUILD ==========")

    pages = extract_pdf_pages()

    if not pages:
        raise RuntimeError("No PDF pages extracted.")

    chunks = create_document_chunks(pages)

    if not chunks:
        raise RuntimeError("No chunks generated.")

    empty_chunks = [
        chunk for chunk in chunks
        if not chunk["text"].strip()
    ]

    if empty_chunks:
        raise RuntimeError("Empty chunks detected.")

    oversized_chunks = [
        chunk for chunk in chunks
        if len(chunk["text"].split()) > 450
    ]

    if oversized_chunks:
        raise RuntimeError("Oversized chunks detected.")

    print("\nPages extracted:", len(pages))
    print("Chunks generated:", len(chunks))

    total = create_vector_store(chunks)

    print("\n========== BUILD COMPLETE ==========")
    print("Stored records:", total)


if __name__ == "__main__":
    main()
