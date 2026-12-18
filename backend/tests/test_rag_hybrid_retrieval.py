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


@pytest.fixture
def mock_retrieval(monkeypatch):
    from app.rag import hybrid_retrieval

    calls = {}

    def mock_semantic(**kwargs):
        calls["semantic"] = kwargs
        return calls.get("semantic_results", [])

    def mock_keyword(**kwargs):
        calls["keyword"] = kwargs
        return calls.get("keyword_results", [])

    def mock_reranker(query, chunks):
        calls["reranker_query"] = query
        calls["reranker_chunks"] = chunks
        return chunks

    monkeypatch.setattr(
        hybrid_retrieval,
        "retrieve_policy_chunks",
        mock_semantic,
    )
    monkeypatch.setattr(
        hybrid_retrieval,
        "retrieve_policy_chunks_by_keyword",
        mock_keyword,
    )
    monkeypatch.setattr(
        hybrid_retrieval,
        "rerank_policy_chunks",
        mock_reranker,
    )

    return calls


def test_hybrid_retrieval_combines_results(
    db_session,
    mock_retrieval,
):
    mock_retrieval["semantic_results"] = [
        make_result(1, "Refunds within 30 days"),
        make_result(2, "Refund approval required"),
    ]

    mock_retrieval["keyword_results"] = [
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
    assert mock_retrieval["reranker_query"] == "refund policy"


def test_hybrid_retrieval_respects_top_k(
    db_session,
    mock_retrieval,
):
    mock_retrieval["semantic_results"] = [
        make_result(1, "Chunk one"),
        make_result(2, "Chunk two"),
        make_result(3, "Chunk three"),
    ]

    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="refund",
        top_k=2,
    )

    assert len(results) == 2


def test_hybrid_retrieval_passes_candidate_k(
    db_session,
    mock_retrieval,
):
    retrieve_hybrid_policy_chunks(
        db_session,
        query="refund",
        top_k=5,
        candidate_k=20,
    )

    assert mock_retrieval["semantic"]["top_k"] == 20
    assert mock_retrieval["keyword"]["top_k"] == 20


def test_hybrid_retrieval_reranks_candidates(
    db_session,
    mock_retrieval,
    monkeypatch,
):
    from app.rag import hybrid_retrieval

    mock_retrieval["semantic_results"] = [
        make_result(1, "Refund policy"),
        make_result(2, "Payment policy"),
    ]

    def reverse_ranking(query, chunks):
        return [
            {**chunk, "relevance_score": 0.95 if chunk["chunk_id"] == 2 else 0.4}
            for chunk in sorted(
                chunks,
                key=lambda item: item["chunk_id"],
                reverse=True,
            )
        ]

    monkeypatch.setattr(
        hybrid_retrieval,
        "rerank_policy_chunks",
        reverse_ranking,
    )

    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="refund",
    )

    assert results[0]["chunk_id"] == 2
    assert results[0]["relevance_score"] == 0.95


def test_hybrid_retrieval_works_with_one_source(
    db_session,
    mock_retrieval,
):
    mock_retrieval["semantic_results"] = [
        make_result(1, "Refund policy"),
    ]

    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="refund",
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == 1
    assert results[0]["rrf_score"] == pytest.approx(1 / 61)


def test_hybrid_retrieval_returns_empty_without_candidates(
    db_session,
    mock_retrieval,
):
    results = retrieve_hybrid_policy_chunks(
        db_session,
        query="unrelated query",
    )

    assert results == []
    assert mock_retrieval.get("reranker_query") is None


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


def test_hybrid_retrieval_rejects_invalid_candidate_k(db_session):
    with pytest.raises(ValueError, match="candidate_k"):
        retrieve_hybrid_policy_chunks(
            db_session,
            query="refund",
            candidate_k=0,
        )


def test_hybrid_retrieval_rejects_invalid_rrf_k(db_session):
    with pytest.raises(ValueError, match="rrf_k"):
        retrieve_hybrid_policy_chunks(
            db_session,
            query="refund",
            rrf_k=0,
        )
