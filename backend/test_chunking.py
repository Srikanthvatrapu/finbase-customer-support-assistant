
from collections import defaultdict

from app.services.pdf_service import extract_pdf_pages
from app.services.chunk_service import create_document_chunks


def main():
    print("\n========== CHUNK VALIDATION TEST ==========\n")

    pages = extract_pdf_pages()
    chunks = create_document_chunks(pages)

    print(f"Total extracted pages: {len(pages)}")
    print(f"Total generated chunks: {len(chunks)}")

    source_stats = defaultdict(lambda: {
        "chunks": 0,
        "pages": set(),
        "sections": set(),
        "empty_chunks": 0,
        "oversized_chunks": 0
    })

    for chunk in chunks:
        text = chunk.get("text", "")
        metadata = chunk.get("metadata", {})
        source = metadata.get("source", "Unknown")

        stats = source_stats[source]

        stats["chunks"] += 1
        stats["pages"].add(metadata.get("page"))
        stats["sections"].add(metadata.get("section"))

        if not text.strip():
            stats["empty_chunks"] += 1

        if len(text.split()) > 700:
            stats["oversized_chunks"] += 1

    for source, stats in source_stats.items():
        print(f"\nPDF: {source}")
        print(f"Chunks: {stats['chunks']}")
        print(f"Pages represented: {len(stats['pages'])}")
        print(f"Sections detected: {len(stats['sections'])}")
        print(f"Empty chunks: {stats['empty_chunks']}")
        print(f"Oversized chunks: {stats['oversized_chunks']}")

    print("\n========== SAMPLE CHUNKS ==========")

    for index, chunk in enumerate(chunks[:5], start=1):
        print(f"\nChunk {index}")
        print("Metadata:", chunk["metadata"])
        print("Word count:", len(chunk["text"].split()))
        print("Text:", chunk["text"][:250])

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    main()
