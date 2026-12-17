from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import pytest

from app.rag.embedding_service import (
    EMBEDDING_DIMENSION,
    generate_embedding,
    generate_embeddings,
)


def test_generate_embedding():
    mock_values = [0.1] * EMBEDDING_DIMENSION

    mock_response = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=mock_values)
        ]
    )

    with patch(
        "app.rag.embedding_service._get_client"
    ) as mock_get_client:
        mock_client = MagicMock()
        mock_client.models.embed_content.return_value = mock_response
        mock_get_client.return_value = mock_client

        result = generate_embedding("Refunds are allowed within 30 days.")

    assert len(result) == EMBEDDING_DIMENSION
    assert result == mock_values


def test_generate_embedding_rejects_empty_text():
    with pytest.raises(ValueError):
        generate_embedding("   ")


def test_generate_embeddings():
    mock_embeddings = [
        SimpleNamespace(values=[0.1] * EMBEDDING_DIMENSION),
        SimpleNamespace(values=[0.2] * EMBEDDING_DIMENSION),
    ]

    mock_response = SimpleNamespace(embeddings=mock_embeddings)

    with patch(
        "app.rag.embedding_service._get_client"
    ) as mock_get_client:
        mock_client = MagicMock()
        mock_client.models.embed_content.return_value = mock_response
        mock_get_client.return_value = mock_client

        result = generate_embeddings(["Policy text 1", "Policy text 2"])

    assert len(result) == 2
    assert all(len(item) == EMBEDDING_DIMENSION for item in result)


def test_generate_embeddings_returns_empty_list():
    assert generate_embeddings([]) == []


def test_generate_embeddings_rejects_empty_text():
    with pytest.raises(ValueError):
        generate_embeddings(["Valid text", ""])
