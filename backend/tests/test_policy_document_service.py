import pytest
from app.models import PolicyDocument, PolicyChunk
from app.rag.embedding_service import EMBEDDING_DIMENSION
from app.services.policy_document_service import save_policy_document


def test_save_policy_document_success(db_session):
    document_data = {
        "document_name": "Refund Policy",
        "original_filename": "refund_policy.pdf",
        "file_type": "pdf",
        "file_path": "uploads/refund_policy.pdf",
        "category": "Refund",
        "version": "1",
    }

    chunks = [
        {
            "chunk_index": 0,
            "content": "Refunds are allowed within 30 days.",
            "page_number": 1,
            "metadata": {"file_type": "pdf"},
        },
        {
            "chunk_index": 1,
            "content": "Refund requests require approval.",
            "page_number": 2,
            "metadata": {"file_type": "pdf"},
        },
    ]

    embeddings = [
        [0.1] * EMBEDDING_DIMENSION,
        [0.2] * EMBEDDING_DIMENSION,
    ]

    document = save_policy_document(
        db_session,
        document_data,
        chunks,
        embeddings,
    )

    saved_document = db_session.get(PolicyDocument, document.id)

    assert saved_document is not None
    assert saved_document.document_name == "Refund Policy"
    assert len(saved_document.chunks) == 2

    saved_chunks = (
        db_session.query(PolicyChunk)
        .filter(PolicyChunk.document_id == document.id)
        .order_by(PolicyChunk.chunk_index)
        .all()
    )

    assert len(saved_chunks) == 2
    assert saved_chunks[0].content == chunks[0]["content"]
    assert saved_chunks[0].page_number == 1
    assert len(saved_chunks[0].embedding) == EMBEDDING_DIMENSION
    assert saved_chunks[0].embedding_model is not None


def test_save_policy_document_rejects_mismatched_embeddings(db_session):
    document_data = {
        "document_name": "Refund Policy",
        "original_filename": "refund_policy.pdf",
        "file_type": "pdf",
        "file_path": "uploads/refund_policy.pdf",
        "category": "Refund",
    }

    chunks = [
        {
            "chunk_index": 0,
            "content": "Refunds are allowed within 30 days.",
            "page_number": 1,
        }
    ]

    embeddings = []

    with pytest.raises(ValueError, match="must match"):
        save_policy_document(
            db_session,
            document_data,
            chunks,
            embeddings,
        )

    assert db_session.query(PolicyDocument).count() == 0


def test_save_policy_document_rejects_invalid_embedding_dimension(db_session):
    document_data = {
        "document_name": "Refund Policy",
        "original_filename": "refund_policy.pdf",
        "file_type": "pdf",
        "file_path": "uploads/refund_policy.pdf",
        "category": "Refund",
    }

    chunks = [
        {
            "chunk_index": 0,
            "content": "Refunds are allowed within 30 days.",
            "page_number": 1,
        }
    ]

    embeddings = [[0.1] * 100]

    with pytest.raises(ValueError, match="dimensions"):
        save_policy_document(
            db_session,
            document_data,
            chunks,
            embeddings,
        )

    assert db_session.query(PolicyDocument).count() == 0
