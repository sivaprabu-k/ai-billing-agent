import json
from unittest.mock import MagicMock, patch
import pytest
from app.rag.reranker import rerank_policy_chunks


@pytest.fixture
def sample_chunks():
    return [
        {
            "chunk_id": 1,
            "content": "Refunds are allowed within 30 days.",
            "document_name": "Refund Policy",
            "rrf_score": 0.03,
        },
        {
            "chunk_id": 2,
            "content": "Payments must be completed within 5 days.",
            "document_name": "Payment Policy",
            "rrf_score": 0.02,
        },
    ]


def mock_gemini_response(scores):
    response = MagicMock()
    response.text = json.dumps({"results": scores})
    return response


@patch("app.rag.reranker._get_client")
def test_reranker_sorts_chunks_by_relevance(
    mock_get_client,
    sample_chunks,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        mock_gemini_response([
            {"chunk_id": 1, "relevance_score": 0.65},
            {"chunk_id": 2, "relevance_score": 0.95},
        ])
    )

    results = rerank_policy_chunks(
        query="How long does payment take?",
        chunks=sample_chunks,
    )

    assert results[0]["chunk_id"] == 2
    assert results[0]["relevance_score"] == 0.95
    assert results[1]["chunk_id"] == 1
    assert results[1]["relevance_score"] == 0.65


def test_reranker_returns_empty_list_for_empty_chunks():
    results = rerank_policy_chunks(
        query="Refund policy",
        chunks=[],
    )

    assert results == []


def test_reranker_rejects_empty_query():
    with pytest.raises(ValueError, match="Search query"):
        rerank_policy_chunks(
            query="",
            chunks=[{"chunk_id": 1, "content": "Refund policy"}],
        )


@patch("app.rag.reranker._get_client")
def test_reranker_rejects_empty_gemini_response(
    mock_get_client,
    sample_chunks,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = None

    mock_client.models.generate_content.return_value = mock_response

    with pytest.raises(RuntimeError, match="empty reranking response"):
        rerank_policy_chunks(
            query="Refund policy",
            chunks=sample_chunks,
        )


@patch("app.rag.reranker._get_client")
def test_reranker_rejects_invalid_json(
    mock_get_client,
    sample_chunks,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = "Invalid JSON"

    mock_client.models.generate_content.return_value = mock_response

    with pytest.raises(RuntimeError, match="invalid reranking response"):
        rerank_policy_chunks(
            query="Refund policy",
            chunks=sample_chunks,
        )


@pytest.mark.parametrize(
    "scores",
    [
        [
            {"chunk_id": 1, "relevance_score": 1.5},
            {"chunk_id": 2, "relevance_score": 0.5},
        ],
        [
            {"chunk_id": 1, "relevance_score": 0.5},
        ],
        [
            {"chunk_id": 1, "relevance_score": 0.5},
            {"chunk_id": 1, "relevance_score": 0.7},
        ],
    ],
)
@patch("app.rag.reranker._get_client")
def test_reranker_rejects_invalid_scores(
    mock_get_client,
    sample_chunks,
    scores,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    mock_client.models.generate_content.return_value = (
        mock_gemini_response(scores)
    )

    with pytest.raises(RuntimeError):
        rerank_policy_chunks(
            query="Refund policy",
            chunks=sample_chunks,
        )
