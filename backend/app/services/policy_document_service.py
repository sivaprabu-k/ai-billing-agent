from sqlalchemy.orm import Session
from app.models import PolicyDocument, PolicyChunk
from app.rag.embedding_service import EMBEDDING_MODEL, EMBEDDING_DIMENSION


def save_policy_document(
    db: Session,
    document_data: dict,
    chunks: list[dict],
    embeddings: list[list[float]],
) -> PolicyDocument:
    """
    Save a policy document and its chunks with embeddings
    in a single database transaction.
    """

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks must match number of embeddings"
        )

    for embedding in embeddings:
        if len(embedding) != EMBEDDING_DIMENSION:
            raise ValueError(
                f"Each embedding must contain "
                f"{EMBEDDING_DIMENSION} dimensions"
            )

    try:
        document = PolicyDocument(**document_data)

        db.add(document)
        db.flush()

        policy_chunks = []

        for chunk, embedding in zip(chunks, embeddings):
            policy_chunk = PolicyChunk(
                document_id=document.id,
                chunk_index=chunk["chunk_index"],
                content=chunk["content"],
                embedding=embedding,
                page_number=chunk.get("page_number"),
                embedding_model=EMBEDDING_MODEL,
                chunk_metadata=chunk.get("metadata", {}),
            )

            policy_chunks.append(policy_chunk)

        db.add_all(policy_chunks)
        db.commit()

        db.refresh(document)

        return document

    except Exception:
        db.rollback()
        raise
