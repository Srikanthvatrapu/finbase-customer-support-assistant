
from pathlib import Path
import re

import chromadb

from app.services.embedding_service import (
    generate_embeddings,
    generate_query_embedding
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

VECTOR_DB_PATH = BASE_DIR / "vector_store"

COLLECTION_NAME = "finbase_knowledge"

BATCH_SIZE = 16

DEFAULT_TOP_K = 5

SEMANTIC_CANDIDATE_LIMIT = 60

# Strict filtering to reduce irrelevant evidence.
MIN_RELEVANCE_SCORE = 0.43


FAQ_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(Q\d{3}\s*:\s*)(.*?)(?=\?)",
    re.IGNORECASE | re.DOTALL
)


SECTION_ONLY_PATTERN = re.compile(
    r"^Section\s+\d+(?:\.\d+)?\s*[:\-–].{0,150}$",
    re.IGNORECASE
)


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "what", "how", "when", "where", "why", "who",
    "does", "do", "did", "can", "could", "would",
    "should", "will", "may", "might", "has", "have",
    "had", "this", "that", "these", "those",
    "to", "of", "in", "on", "for", "from", "with",
    "and", "or", "by", "at", "about", "me", "my",
    "your", "their", "it", "its", "be", "been",
    "being", "provide", "explain", "tell", "please",
    "i", "we", "they", "you", "finbase"
}


BROAD_QUERY_PATTERN = re.compile(
    r"^\s*(what is|what are|define|explain)\b",
    re.IGNORECASE
)


# ============================================================
# CHROMADB CONNECTION
# ============================================================

def get_chroma_client():

    VECTOR_DB_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    return chromadb.PersistentClient(
        path=str(VECTOR_DB_PATH)
    )


def get_collection():

    client = get_chroma_client()

    return client.get_collection(
        name=COLLECTION_NAME
    )


# ============================================================
# VECTOR DATABASE CREATION
# ============================================================

def create_vector_store(chunks: list):

    """Rebuild and populate the persistent collection."""

    if not chunks:
        raise ValueError("No chunks provided.")

    client = get_chroma_client()

    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    total_chunks = len(chunks)

    print(
        f"Storing {total_chunks} chunks in ChromaDB..."
    )

    for start in range(0, total_chunks, BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        texts = [
            item["text"] for item in batch
        ]

        embeddings = generate_embeddings(texts)

        ids = [
            f"finbase_chunk_{index}"
            for index in range(start, start + len(batch))
        ]

        metadatas = []

        for item in batch:

            metadata = item.get("metadata", {})

            metadatas.append({
                "source": str(
                    metadata.get("source", "Unknown")
                ),
                "page": int(
                    metadata.get("page", 0)
                ),
                "section": str(
                    metadata.get("section", "Not detected")
                ),
                "chunk_number": int(
                    metadata.get("chunk_number", 0)
                )
            })

        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            f"Stored {min(start + len(batch), total_chunks)}/{total_chunks}"
        )

    return collection.count()


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text: str) -> str:

    text = str(text or "").lower()

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text
    )

    return " ".join(text.split())


def normalize_token(word: str) -> str:

    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"

    if (
        len(word) > 4
        and word.endswith("s")
        and not word.endswith("ss")
    ):
        return word[:-1]

    return word


def tokenize(text: str) -> set:

    words = re.findall(
        r"[a-z0-9]+",
        str(text or "").lower()
    )

    return {
        normalize_token(word)
        for word in words
        if len(word) > 1 and word not in STOP_WORDS
    }


# ============================================================
# FAQ EXTRACTION
# ============================================================

def extract_faq_question(text: str):

    match = FAQ_PATTERN.search(text or "")

    if not match:
        return ""

    return match.group(2).strip()


def is_faq_chunk(text: str) -> bool:

    return bool(
        FAQ_PATTERN.search(text or "")
    )


# ============================================================
# IRRELEVANT CHUNK FILTERING
# ============================================================

def is_table_of_contents(text: str) -> bool:

    if not text:
        return True

    lower_text = text.lower()

    if "table of contents" in lower_text:
        return True

    links = re.findall(
        r"\[[^\]]+\]\([^)]+\)",
        text
    )

    return len(links) >= 3


def is_metadata_only(text: str) -> bool:

    if not text:
        return True

    text = text.strip()

    # Remove chunks containing only a section heading.
    if SECTION_ONLY_PATTERN.fullmatch(text):
        return True

    return False


# ============================================================
# RELEVANCE CALCULATION
# ============================================================

def calculate_overlap(
    question_tokens: set,
    document_tokens: set
):

    if not question_tokens:
        return 0.0

    return (
        len(question_tokens & document_tokens)
        / len(question_tokens)
    )


def calculate_specificity_penalty(
    question_tokens: set,
    faq_tokens: set
):

    if not question_tokens or not faq_tokens:
        return 0.0

    extra_tokens = faq_tokens - question_tokens

    extra_ratio = len(extra_tokens) / max(
        len(faq_tokens),
        1
    )

    return min(
        0.25,
        extra_ratio * 0.35
    )


def is_broad_question(question: str) -> bool:

    return bool(
        BROAD_QUERY_PATTERN.search(question.strip())
    )


def calculate_relevance(
    question: str,
    result: dict,
    semantic_score: float = 0.0
) -> float:

    """
    Hybrid relevance scoring.

    FAQ chunks:
        Semantic similarity
        FAQ question overlap
        General keyword overlap
        Exact phrase match
        Intent mismatch penalty

    Normal chunks:
        Semantic similarity
        Document keyword overlap
        Section keyword overlap
        Exact phrase match
    """

    question_tokens = tokenize(question)

    if not question_tokens:
        return 0.0

    document_text = result.get("text", "")

    metadata = result.get("metadata", {})

    section_text = metadata.get("section", "")

    document_tokens = tokenize(
        document_text + " " + section_text
    )

    document_overlap = calculate_overlap(
        question_tokens,
        document_tokens
    )

    normalized_question = normalize_text(question)

    normalized_document = normalize_text(
        document_text
    )

    phrase_match = (
        1.0
        if normalized_question
        and normalized_question in normalized_document
        else 0.0
    )

    broad_question = is_broad_question(question)

    if is_faq_chunk(document_text):

        faq_question = extract_faq_question(
            document_text
        )

        faq_tokens = tokenize(faq_question)

        faq_overlap = calculate_overlap(
            question_tokens,
            faq_tokens
        )

        specificity_penalty = calculate_specificity_penalty(
            question_tokens,
            faq_tokens
        )

        score = (
            0.32 * semantic_score
            + 0.40 * faq_overlap
            + 0.18 * document_overlap
            + 0.10 * phrase_match
        )

        score -= specificity_penalty

        if broad_question:
            score -= 0.18

    else:

        section_tokens = tokenize(section_text)

        section_overlap = calculate_overlap(
            question_tokens,
            section_tokens
        )

        score = (
            0.40 * semantic_score
            + 0.40 * document_overlap
            + 0.10 * section_overlap
            + 0.10 * phrase_match
        )

        if broad_question:
            score += 0.08

    return round(
        max(0.0, min(1.0, score)),
        4
    )


# ============================================================
# SEMANTIC RETRIEVAL
# ============================================================

def get_semantic_candidates(
    collection,
    question: str,
    total_records: int
):

    query_embedding = generate_query_embedding(
        question
    )

    candidate_count = min(
        SEMANTIC_CANDIDATE_LIMIT,
        total_records
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=candidate_count,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    candidates = {}

    ids = results.get("ids", [[]])[0]

    documents = results.get("documents", [[]])[0]

    metadatas = results.get("metadatas", [[]])[0]

    distances = results.get("distances", [[]])[0]

    for index, document_id in enumerate(ids):

        text = documents[index]

        metadata = metadatas[index] or {}

        distance = float(distances[index])

        semantic_score = max(
            0.0,
            min(1.0, 1.0 - distance / 2.0)
        )

        candidates[document_id] = {
            "id": document_id,
            "text": text,
            "metadata": metadata,
            "distance": distance,
            "semantic_score": semantic_score
        }

    return candidates


# ============================================================
# KEYWORD RETRIEVAL
# ============================================================

def get_keyword_candidates(collection):

    """
    Read existing documents without regenerating embeddings.

    This scans the stored chunks in memory and performs
    lightweight keyword matching.
    """

    stored = collection.get(
        include=[
            "documents",
            "metadatas"
        ]
    )

    candidates = {}

    ids = stored.get("ids", [])

    documents = stored.get("documents", [])

    metadatas = stored.get("metadatas", [])

    for index, document_id in enumerate(ids):

        candidates[document_id] = {
            "id": document_id,
            "text": documents[index],
            "metadata": metadatas[index] or {},
            "distance": 1.0,
            "semantic_score": 0.0
        }

    return candidates


# ============================================================
# DUPLICATE REMOVAL
# ============================================================

def remove_duplicate_results(
    results: list,
    limit: int
):

    unique_results = []

    seen_texts = set()

    seen_faq_questions = set()

    for result in results:

        text = result.get("text", "")

        normalized = normalize_text(text)

        if not normalized:
            continue

        if normalized in seen_texts:
            continue

        seen_texts.add(normalized)

        if is_faq_chunk(text):

            faq_question = normalize_text(
                extract_faq_question(text)
            )

            if faq_question in seen_faq_questions:
                continue

            seen_faq_questions.add(faq_question)

        unique_results.append(result)

        if len(unique_results) >= limit:
            break

    return unique_results


# ============================================================
# MAIN HYBRID SEARCH FUNCTION
# ============================================================

def search_documents(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    candidate_multiplier: int = 8
):

    """
    Hybrid retrieval pipeline:

    1. Semantic retrieval.
    2. Keyword retrieval.
    3. Candidate merging.
    4. Relevance calculation.
    5. Weak evidence filtering.
    6. Duplicate suppression.
    7. Return ranked evidence.
    """

    if not question or not question.strip():
        raise ValueError(
            "Question cannot be empty."
        )

    if top_k < 1:
        raise ValueError(
            "top_k must be at least 1."
        )

    collection = get_collection()

    total_records = collection.count()

    if total_records == 0:
        return []

    print("Running semantic retrieval...")

    semantic_candidates = get_semantic_candidates(
        collection,
        question,
        total_records
    )

    print("Running keyword retrieval...")

    keyword_candidates = get_keyword_candidates(
        collection
    )

    # Merge semantic and keyword candidates.
    candidates = keyword_candidates

    for document_id, candidate in semantic_candidates.items():

        candidates[document_id] = candidate

    matches = []

    for candidate in candidates.values():

        text = candidate.get("text", "")

        if is_table_of_contents(text):
            continue

        if is_metadata_only(text):
            continue

        candidate["relevance_score"] = calculate_relevance(
            question,
            candidate,
            candidate.get("semantic_score", 0.0)
        )

        if (
            candidate["relevance_score"]
            < MIN_RELEVANCE_SCORE
        ):
            continue

        matches.append(candidate)

    matches.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    final_results = remove_duplicate_results(
        matches,
        top_k
    )

    print(
        f"Semantic candidates: {len(semantic_candidates)}"
    )

    print(
        f"Total chunks examined: {len(candidates)}"
    )

    print(
        f"Relevant results returned: {len(final_results)}"
    )

    return final_results
