from sqlalchemy.orm import Session
from app.models import PolicyChunk, PolicyDocument
from app.rag.embedding_service import generate_query_embedding
from sqlalchemy import func, literal_column


def retrieve_policy_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    category: str | None = None,
) -> list[dict]:
    """
    Retrieve the most relevant policy chunks using cosine similarity.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    query_embedding = generate_query_embedding(query)

    distance = PolicyChunk.embedding.cosine_distance(query_embedding)

    query_result = (
        db.query(
            PolicyChunk,
            PolicyDocument.document_name,
            PolicyDocument.category,
            distance.label("distance"),
        )
        .join(
            PolicyDocument,
            PolicyChunk.document_id == PolicyDocument.id,
        )
        .filter(PolicyChunk.embedding.isnot(None))
        .filter(PolicyDocument.status == "Indexed")
    )   

    if category:
        query_result = query_result.filter(
            PolicyDocument.category == category
        )

    results = (
        query_result
        .order_by(distance)
        .limit(top_k)
        .all()
    )

    retrieved_chunks = []

    for chunk, document_name, document_category, distance_value in results:
        retrieved_chunks.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "document_name": document_name,
            "category": document_category,
            "content": chunk.content,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index,
            "similarity_score": round(1 - distance_value, 4),
            "metadata": chunk.chunk_metadata,
        })

    return retrieved_chunks


def retrieve_policy_chunks_by_keyword(
    db: Session,
    query: str,
    top_k: int = 5,
    category: str | None = None,
) -> list[dict]:
    """
    Retrieve policy chunks using PostgreSQL full-text search.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    search_config = literal_column("'english'")

    search_vector = func.to_tsvector(
        search_config,
        PolicyChunk.content,
    )

    search_query = func.websearch_to_tsquery(
        search_config,
        query,
    )

    rank = func.ts_rank_cd(search_vector, search_query)

    query_result = (
        db.query(
            PolicyChunk,
            PolicyDocument.document_name,
            PolicyDocument.category,
            rank.label("rank"),
        )
        .join(
            PolicyDocument,
            PolicyChunk.document_id == PolicyDocument.id,
        )
        .filter(PolicyDocument.status == "Indexed")
        .filter(search_vector.op("@@")(search_query))
    )

    if category:
        query_result = query_result.filter(
            PolicyDocument.category == category
        )

    results = (
        query_result
        .order_by(rank.desc())
        .limit(top_k)
        .all()
    )

    retrieved_chunks = []

    for chunk, document_name, document_category, rank_value in results:
        retrieved_chunks.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "document_name": document_name,
            "category": document_category,
            "content": chunk.content,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index,
            "keyword_score": round(float(rank_value), 4),
            "metadata": chunk.chunk_metadata,
        })

    return retrieved_chunks
