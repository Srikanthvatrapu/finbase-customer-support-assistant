
import re


CHUNK_SIZE = 450
CHUNK_OVERLAP = 70

SECTION_PATTERN = re.compile(
    r"(?im)^\s*(Section\s+\d+(?:\.\d+)?\s*[:\-–].*)$"
)

# Detect FAQ entries such as Q001:, Q037:, Q100:
FAQ_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(Q\d{3}\s*:)"
)


def clean_text(text: str) -> str:
    """Clean extracted PDF text."""

    text = text.replace("\x00", " ")
    text = text.replace("\u00a0", " ")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_by_sections(
    text: str,
    previous_section: str = "Not detected"
):
    """Split text using section headings."""

    matches = list(SECTION_PATTERN.finditer(text))

    if not matches:
        return [(text, previous_section)], previous_section

    blocks = []
    current_position = 0
    current_section = previous_section

    for match in matches:

        preceding_text = text[
            current_position:match.start()
        ].strip()

        if preceding_text:
            blocks.append(
                (preceding_text, current_section)
            )

        current_section = match.group(1).strip()
        current_position = match.start()

    remaining_text = text[current_position:].strip()

    if remaining_text:
        blocks.append(
            (remaining_text, current_section)
        )

    return blocks, current_section


def split_faq_entries(text: str):
    """
    Separate individual FAQ questions and their answers.
    Each Q001, Q002, etc. becomes its own entry.
    """

    matches = list(FAQ_PATTERN.finditer(text))

    if len(matches) < 2:
        return [text.strip()] if text.strip() else []

    entries = []

    # Preserve content before the first FAQ question.
    prefix = text[:matches[0].start()].strip()

    if prefix:
        entries.append(prefix)

    for index, match in enumerate(matches):

        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        entry = text[start:end].strip()

        if entry:
            entries.append(entry)

    return entries


def split_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
):
    """Split long text into overlapping word-based chunks."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    words = text.split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):

        end = min(
            start + chunk_size,
            len(words)
        )

        chunk = " ".join(words[start:end]).strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def create_document_chunks(pages: list):
    """Create FAQ-aware chunks with source metadata."""

    all_chunks = []

    current_source = None
    current_section = "Not detected"

    for page_data in pages:

        metadata = page_data.get("metadata", {})

        source = metadata.get("source", "Unknown")
        page_number = metadata.get("page", 0)

        if source != current_source:
            current_source = source
            current_section = "Not detected"

        page_text = clean_text(
            page_data.get("text", "")
        )

        if not page_text:
            continue

        section_blocks, current_section = split_by_sections(
            page_text,
            current_section
        )

        page_chunk_number = 0

        for block_text, section_name in section_blocks:

            # Split FAQ directories into individual Q&A entries.
            faq_entries = split_faq_entries(block_text)

            for faq_entry in faq_entries:

                entry_chunks = split_into_chunks(faq_entry)

                for chunk_text in entry_chunks:

                    all_chunks.append({
                        "text": chunk_text,
                        "metadata": {
                            "source": str(source),
                            "page": int(page_number),
                            "section": str(section_name),
                            "chunk_number": int(page_chunk_number)
                        }
                    })

                    page_chunk_number += 1

    print(
        f"\nTotal generated chunks: {len(all_chunks)}"
    )

    return all_chunks
