
from pathlib import Path
import pymupdf


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"


def extract_pdf_pages():
    """
    Extract text from every PDF in the data directory.
    Page numbers are stored starting from 1.
    """

    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"PDF data directory not found: {DATA_DIR}"
        )

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {DATA_DIR}"
        )

    extracted_pages = []

    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")

        try:
            with pymupdf.open(pdf_path) as document:

                for page_index, page in enumerate(document):
                    text = page.get_text("text").strip()

                    if not text:
                        continue

                    extracted_pages.append({
                        "text": text,
                        "metadata": {
                            "source": pdf_path.name,
                            "page": page_index + 1
                        }
                    })

        except Exception as error:
            print(
                f"Could not process {pdf_path.name}: {error}"
            )
            raise

    print(
        f"\nTotal extracted pages: {len(extracted_pages)}"
    )

    return extracted_pages
