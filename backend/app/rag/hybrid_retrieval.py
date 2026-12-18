from sqlalchemy.orm import Session
from app.rag.retrieval import (
    retrieve_policy_chunks,
    retrieve_policy_chunks_by_keyword,
)
from app.rag.reranker import rerank_policy_chunks


def retrieve_hybrid_policy_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    candidate_k: int = 20,
    category: str | None = None,
    rrf_k: int = 60,
) -> list[dict]:
    """
    Retrieve policy chunks using semantic and keyword search,
    combine rankings using RRF, and rerank candidates using Gemini.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    if candidate_k <= 0:
        raise ValueError("candidate_k must be greater than zero")

    if rrf_k <= 0:
        raise ValueError("rrf_k must be greater than zero")

    semantic_results = retrieve_policy_chunks(
        db=db,
        query=query,
        top_k=candidate_k,
        category=category,
    )

    keyword_results = retrieve_policy_chunks_by_keyword(
        db=db,
        query=query,
        top_k=candidate_k,
        category=category,
    )

    fused_results = {}

    for ranked_results in (semantic_results, keyword_results):
        for rank, result in enumerate(ranked_results, start=1):
            chunk_id = result["chunk_id"]

            if chunk_id not in fused_results:
                fused_results[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                }

            fused_results[chunk_id]["rrf_score"] += (
                1 / (rrf_k + rank)
            )

    candidate_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True,
    )[:candidate_k]

    if not candidate_results:
        return []


    reranked_results = rerank_policy_chunks(
        query=query,
        chunks=candidate_results,
    )

    return reranked_results[:top_k]
