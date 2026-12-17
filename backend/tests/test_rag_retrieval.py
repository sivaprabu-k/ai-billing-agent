from unittest.mock import patch
import pytest
from app.models import PolicyDocument, PolicyChunk
from app.rag.embedding_service import EMBEDDING_DIMENSION


def create_policy_document(
    db_session,
    document_name,
    category,
    chunks,
):
    document = PolicyDocument(
        document_name=document_name,
        original_filename=f"{document_name}.pdf",
        file_type="pdf",
        file_path=f"uploads/{document_name}.pdf",
        category=category,
        version="1",
        status="Indexed",
    )

    db_session.add(document)
    db_session.flush()

    policy_chunks = []

    for index, chunk in enumerate(chunks):
        policy_chunks.append(
            PolicyChunk(
                document_id=document.id,
                chunk_index=index,
                content=chunk["content"],
                embedding=chunk["embedding"],
                page_number=chunk.get("page_number"),
                embedding_model="gemini-embedding-001",
                chunk_metadata={},
            )
        )

    db_session.add_all(policy_chunks)
    db_session.flush()

    return document


def make_embedding(position):
    embedding = [0.0] * EMBEDDING_DIMENSION
    embedding[position] = 1.0
    return embedding


@pytest.fixture
def indexed_policy_documents(db_session):
    create_policy_document(
        db_session,
        "Refund Policy",
        "Refund",
        [
            {
                "content": "Refunds are allowed within 30 days.",
                "embedding": make_embedding(0),
                "page_number": 1,
            },
            {
                "content": "Refund requests require approval.",
                "embedding": make_embedding(1),
                "page_number": 2,
            },
        ],
    )

    create_policy_document(
        db_session,
        "Payment Policy",
        "Payment",
        [
            {
                "content": "Payments are processed within 5 days.",
                "embedding": make_embedding(2),
                "page_number": 1,
            },
        ],
    )


@patch("app.rag.retrieval.generate_query_embedding")
def test_retrieve_relevant_policy_chunks(
    mock_embedding,
    db_session,
    indexed_policy_documents,
):
    from app.rag.retrieval import retrieve_policy_chunks

    mock_embedding.return_value = make_embedding(0)

    results = retrieve_policy_chunks(
        db_session,
        query="Can I request a refund?",
    )

    assert len(results) == 3
    assert results[0]["content"] == (
        "Refunds are allowed within 30 days."
    )
    assert results[0]["similarity_score"] == 1.0
    assert results[0]["document_name"] == "Refund Policy"
    assert results[0]["page_number"] == 1


@patch("app.rag.retrieval.generate_query_embedding")
def test_retrieve_respects_top_k(
    mock_embedding,
    db_session,
    indexed_policy_documents,
):
    from app.rag.retrieval import retrieve_policy_chunks

    mock_embedding.return_value = make_embedding(0)

    results = retrieve_policy_chunks(
        db_session,
        query="Refund policy",
        top_k=2,
    )

    assert len(results) == 2


@patch("app.rag.retrieval.generate_query_embedding")
def test_retrieve_filters_by_category(
    mock_embedding,
    db_session,
    indexed_policy_documents,
):
    from app.rag.retrieval import retrieve_policy_chunks

    mock_embedding.return_value = make_embedding(0)

    results = retrieve_policy_chunks(
        db_session,
        query="Policy information",
        category="Refund",
    )

    assert len(results) == 2
    assert all(
        result["category"] == "Refund"
        for result in results
    )


def test_retrieve_rejects_empty_query(db_session):
    from app.rag.retrieval import retrieve_policy_chunks

    with pytest.raises(ValueError, match="Search query"):
        retrieve_policy_chunks(
            db_session,
            query="",
        )


def test_retrieve_rejects_invalid_top_k(db_session):
    from app.rag.retrieval import retrieve_policy_chunks

    with pytest.raises(ValueError, match="top_k"):
        retrieve_policy_chunks(
            db_session,
            query="Refund policy",
            top_k=0,
        )


@patch("app.rag.retrieval.generate_query_embedding")
def test_retrieve_returns_empty_list_when_no_matches(
    mock_embedding,
    db_session,
):
    from app.rag.retrieval import retrieve_policy_chunks

    mock_embedding.return_value = make_embedding(0)

    results = retrieve_policy_chunks(
        db_session,
        query="Refund policy",
    )

    assert results == []
