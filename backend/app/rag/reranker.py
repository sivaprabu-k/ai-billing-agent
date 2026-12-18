import json
from app.rag.embedding_service import _get_client


RERANKING_MODEL = "gemini-2.5-flash"


def rerank_policy_chunks(
    query: str,
    chunks: list[dict],
) -> list[dict]:
    """
    Rerank policy chunks based on their relevance to a user query.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if not chunks:
        return []

    client = _get_client()

    candidates = [
        {
            "chunk_id": chunk["chunk_id"],
            "content": chunk["content"],
        }
        for chunk in chunks
    ]

    prompt = f"""
You are a policy document relevance evaluator.

Evaluate how relevant each policy chunk is to the user's query.

User query:
{query}

Policy chunks:
{json.dumps(candidates, ensure_ascii=False)}

Return ONLY valid JSON in this format:
{{
    "results": [
        {{
            "chunk_id": 1,
            "relevance_score": 0.95
        }}
    ]
}}

Scoring rules:
- Score must be between 0 and 1.
- 1.0 means highly relevant.
- 0.0 means completely irrelevant.
- Consider semantic relevance, not just keyword overlap.
- Include every supplied chunk exactly once.
"""

    response = client.models.generate_content(
        model=RERANKING_MODEL,
        contents=prompt,
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty reranking response")

    try:
        scored_results = json.loads(response.text)
        scores = scored_results["results"]
    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise RuntimeError(
            "Gemini returned an invalid reranking response"
        ) from error

    score_map = {}

    for item in scores:
        chunk_id = item.get("chunk_id")
        score = item.get("relevance_score")

        if (
            isinstance(chunk_id, bool)
            or not isinstance(chunk_id, int)
            or not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 1
            or chunk_id in score_map
        ):
            raise RuntimeError("Gemini returned invalid relevance scores")

        score_map[chunk_id] = float(score)

    expected_ids = {chunk["chunk_id"] for chunk in chunks}

    if set(score_map) != expected_ids:
        raise RuntimeError(
            "Gemini did not return scores for all supplied chunks"
        )

    reranked_chunks = []

    for chunk in chunks:
        reranked_chunk = {
            **chunk,
            "relevance_score": score_map[chunk["chunk_id"]],
        }
        reranked_chunks.append(reranked_chunk)

    return sorted(
        reranked_chunks,
        key=lambda item: item["relevance_score"],
        reverse=True,
    )
