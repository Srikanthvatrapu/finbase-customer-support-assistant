
from app.services.pdf_service import extract_pdf_pages


documents = extract_pdf_pages()

print("\n========== EXTRACTION RESULTS ==========")

print("Total pages extracted:", len(documents))

print("\nFirst extracted page:")

if documents:
    first_page = documents[0]

    print("Source:", first_page["metadata"]["source"])
    print("Page:", first_page["metadata"]["page"])
    print("Text preview:")
    print(first_page["text"][:1000])
else:
    print("No readable text found.")
