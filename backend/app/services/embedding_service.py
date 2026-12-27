
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"

_model = None


def get_embedding_model():
    """Load the embedding model once."""

    global _model

    if _model is None:
        print(
            f"Loading embedding model: {MODEL_NAME}"
        )

        _model = SentenceTransformer(
            MODEL_NAME,
            device="cpu"
        )

    return _model


def generate_embeddings(texts: list):
    """Generate document embeddings."""

    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        batch_size=8,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embeddings.tolist()


def generate_query_embedding(question: str):
    """Generate an embedding for a user question."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    model = get_embedding_model()

    embedding = model.encode(
        [question],
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embedding[0].tolist()
