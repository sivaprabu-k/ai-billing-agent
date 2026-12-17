from google import genai
from google.genai import types
from app.config import settings


EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768


def _get_client():
    """Initialize the Gemini client using application settings."""

    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not configured")

    return genai.Client(api_key=settings.GEMINI_API_KEY)


def generate_embedding(text: str) -> list[float]:
    """Generate an embedding for a single document chunk."""

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    client = _get_client()

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no embedding")

    embedding = response.embeddings[0].values

    if len(embedding) != EMBEDDING_DIMENSION:
        raise RuntimeError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"received {len(embedding)}"
        )

    return embedding


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple document chunks."""

    if not texts:
        return []

    if any(not text or not text.strip() for text in texts):
        raise ValueError("All texts must contain non-empty content")

    client = _get_client()

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    if not response.embeddings or len(response.embeddings) != len(texts):
        raise RuntimeError("Gemini returned an unexpected number of embeddings")

    embeddings = [item.values for item in response.embeddings]

    for embedding in embeddings:
        if len(embedding) != EMBEDDING_DIMENSION:
            raise RuntimeError("Gemini returned an unexpected embedding dimension")

    return embeddings


def generate_query_embedding(query: str) -> list[float]:
    """
    Generate an embedding for a user's search query.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    client = _get_client()

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no query embedding")

    embedding = response.embeddings[0].values

    if len(embedding) != EMBEDDING_DIMENSION:
        raise RuntimeError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"received {len(embedding)}"
        )

    return embedding
