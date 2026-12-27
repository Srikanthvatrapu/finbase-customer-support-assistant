
from app.services.vector_store_service import search_documents

question = "What is a fixed deposit?"

print("\n========== FIXED DEPOSIT EVIDENCE INSPECTION ==========")

results = search_documents(question, top_k=5)

if not results:
    print("No results found.")
else:
    for index, result in enumerate(results, start=1):
        metadata = result.get("metadata", {})

        print(f"\n{'=' * 70}")
        print(f"RESULT {index}")
        print(f"Source: {metadata.get('source')}")
        print(f"Page: {metadata.get('page')}")
        print(f"Section: {metadata.get('section')}")
        print(f"\nFULL DOCUMENT TEXT:\n")
        print(result.get("text", ""))

print("\n========== INSPECTION COMPLETE ==========")
