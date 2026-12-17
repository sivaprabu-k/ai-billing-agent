from unittest.mock import patch
import pytest
from app.rag.hybrid_retrieval import retrieve_hybrid_policy_chunks


def make_result(chunk_id, content):
    return {
        "chunk_id": chunk_id,
        "document_id": 1,
        "document_name": "Refund Policy",
        "category": "Refund",
        "content": content,
        "page_number": 1,
        "chunk_index": chunk_id,
        "metadata": {},
    }


@patch("app.rag.hybrid_retrieval.retrieve_policy_chunks_by_keyword")
@patch("app.rag.hybrid_retrieval.retrieve_policy_chunks")
def test_hybrid_retrieval_combines_results(
    mock_semantic,
    mock_keyword,
    db_session,
):
    mock_semantic.return_value = [
        make_result(1, "Refunds within 30 days"),
        make_result(2, "Refund approval required"),
    ]

    mock_keyword.return_value = [
        make_result(2, "Refund approval required"),
        make_result(3, "Payment refund process"),
    ]

    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="refund policy",
    )

    assert len(results) == 3
    assert results[0]["chunk_id"] == 2
    assert results[0]["rrf_score"] == pytest.approx(
        (1 / 62) + (1 / 61)
    )


@patch("app.rag.hybrid_retrieval.retrieve_policy_chunks_by_keyword")
@patch("app.rag.hybrid_retrieval.retrieve_policy_chunks")
def test_hybrid_retrieval_respects_top_k(
    mock_semantic,
    mock_keyword,
    db_session,
):
    mock_semantic.return_value = [
        make_result(1, "Chunk one"),
        make_result(2, "Chunk two"),
    ]

    mock_keyword.return_value = [
        make_result(3, "Chunk three"),
        make_result(4, "Chunk four"),
    ]

    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="refund",
        top_k=2,
    )

    assert len(results) == 2


@patch("app.rag.hybrid_retrieval.retrieve_policy_chunks_by_keyword")
@patch("app.rag.hybrid_retrieval.retrieve_policy_chunks")
def test_hybrid_retrieval_works_with_one_retrieval_source(
    mock_semantic,
    mock_keyword,
    db_session,
):
    mock_semantic.return_value = [
        make_result(1, "Refund policy"),
    ]

    mock_keyword.return_value = []

    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="refund",
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == 1
    assert results[0]["rrf_score"] == pytest.approx(1 / 61)


def test_hybrid_retrieval_rejects_empty_query(db_session):
    with pytest.raises(ValueError, match="Search query"):
        retrieve_hybrid_policy_chunks(
            db_session,
            query="",
        )


def test_hybrid_retrieval_rejects_invalid_top_k(db_session):
    with pytest.raises(ValueError, match="top_k"):
        retrieve_hybrid_policy_chunks(
            db_session,
            query="refund",
            top_k=0,
        )


def test_hybrid_retrieval_rejects_invalid_rrf_k(db_session):
    with pytest.raises(ValueError, match="rrf_k"):
        retrieve_hybrid_policy_chunks(
            db_session,
            query="refund",
            rrf_k=0,
        )
