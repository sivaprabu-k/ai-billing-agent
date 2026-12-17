
import pytest

from tests.test_rag_retrieval import (
    create_policy_document,
    make_embedding,
    indexed_policy_documents,
)


def test_keyword_retrieval_finds_matching_chunks(
    db_session,
    indexed_policy_documents,
):
    from app.rag.retrieval import retrieve_policy_chunks_by_keyword

    results = retrieve_policy_chunks_by_keyword(
        db_session,
        query="refunds 30 days",
    )

    assert len(results) >= 1
    assert results[0]["content"] == (
        "Refunds are allowed within 30 days."
    )
    assert results[0]["document_name"] == "Refund Policy"
    assert "keyword_score" in results[0]


def test_keyword_retrieval_respects_top_k(
    db_session,
    indexed_policy_documents,
):
    from app.rag.retrieval import retrieve_policy_chunks_by_keyword

    results = retrieve_policy_chunks_by_keyword(
        db_session,
        query="refund",
        top_k=1,
    )

    assert len(results) <= 1


def test_keyword_retrieval_filters_by_category(
    db_session,
    indexed_policy_documents,
):
    from app.rag.retrieval import retrieve_policy_chunks_by_keyword

    results = retrieve_policy_chunks_by_keyword(
        db_session,
        query="policy",
        category="Refund",
    )

    assert all(
        result["category"] == "Refund"
        for result in results
    )


def test_keyword_retrieval_rejects_empty_query(db_session):
    from app.rag.retrieval import retrieve_policy_chunks_by_keyword

    with pytest.raises(ValueError, match="Search query"):
        retrieve_policy_chunks_by_keyword(
            db_session,
            query="",
        )


def test_keyword_retrieval_rejects_invalid_top_k(db_session):
    from app.rag.retrieval import retrieve_policy_chunks_by_keyword

    with pytest.raises(ValueError, match="top_k"):
        retrieve_policy_chunks_by_keyword(
            db_session,
            query="refund",
            top_k=0,
        )


def test_keyword_retrieval_returns_empty_list_when_no_matches(
    db_session,
):
    from app.rag.retrieval import retrieve_policy_chunks_by_keyword

    results = retrieve_policy_chunks_by_keyword(
        db_session,
        query="automobile insurance",
    )

    assert results == []
