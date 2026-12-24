from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.agents.state import AgentResult, AgentState, Evidence
from app.rag.hybrid_retrieval import retrieve_hybrid_policy_chunks


AGENT_NAME = "policy_research"

DEFAULT_TOP_K = 5
DEFAULT_CANDIDATE_K = 20


def _build_failure_result(
    message: str,
    retryable: bool = False,
) -> dict:
    """Build a consistent Policy Research failure response."""

    result: AgentResult = {
        "agent": AGENT_NAME,
        "status": "failed",
        "summary": message,
        "data": {},
    }

    return {
        "agent_results": [result],
        "errors": [
            {
                "agent": AGENT_NAME,
                "error_type": "policy_research_error",
                "message": message,
                "retryable": retryable,
            }
        ],
        "final_response": message,
        "workflow_status": "failed",
        "current_agent": AGENT_NAME,
    }


def policy_research_node(
    state: AgentState,
    db: Session,
) -> dict:
    """
    Research relevant billing policies using the existing
    hybrid retrieval, RRF, and Gemini reranking pipeline.

    This agent is strictly read-only.
    """

    query = state.get("query", "").strip()

    if not query:
        return _build_failure_result(
            message="A valid query is required for policy research."
        )

    try:
        # Reuse the existing RAG pipeline.
        retrieved_chunks = retrieve_hybrid_policy_chunks(
            db=db,
            query=query,
            top_k=DEFAULT_TOP_K,
            candidate_k=DEFAULT_CANDIDATE_K,
        )

        # A successful search with no results is not an error.
        if not retrieved_chunks:
            message = (
                "Policy research completed, but no relevant "
                "policy documents were found for this request."
            )

            result: AgentResult = {
                "agent": AGENT_NAME,
                "status": "completed",
                "summary": message,
                "data": {
                    "retrieved_count": 0,
                    "policies": [],
                },
            }

            return {
                "agent_results": [result],
                "final_response": message,
                "workflow_status": "completed",
                "current_agent": AGENT_NAME,
            }

        # Convert retrieved chunks into shared evidence.
        evidence: list[Evidence] = []

        policies = []

        for chunk in retrieved_chunks:
            chunk_id = chunk["chunk_id"]
            document_id = chunk["document_id"]
            document_name = chunk["document_name"]
            category = chunk["category"]
            content = chunk["content"]
            page_number = chunk["page_number"]
            relevance_score = chunk.get("relevance_score")

            evidence.append({
                "source": "policy",
                "source_id": chunk_id,
                "content": (
                    f"Document: {document_name}; "
                    f"Document ID: {document_id}; "
                    f"Category: {category}; "
                    f"Page: {page_number}; "
                    f"Chunk ID: {chunk_id}. "
                    f"Policy content: {content}"
                ),
                "relevance_score": relevance_score,
            })

            policies.append({
                "chunk_id": chunk_id,
                "document_id": document_id,
                "document_name": document_name,
                "category": category,
                "page_number": page_number,
                "chunk_index": chunk["chunk_index"],
                "relevance_score": relevance_score,
                "rrf_score": chunk.get("rrf_score"),
                "content": content,
                "metadata": chunk.get("metadata"),
            })

        message = (
            f"Policy research completed successfully. "
            f"Retrieved {len(policies)} relevant policy chunk(s)."
        )

        result: AgentResult = {
            "agent": AGENT_NAME,
            "status": "completed",
            "summary": message,
            "data": {
                "retrieved_count": len(policies),
                "policies": policies,
            },
        }

        return {
            "agent_results": [result],
            "evidence": evidence,
            "final_response": message,
            "workflow_status": "completed",
            "current_agent": AGENT_NAME,
        }

    except (SQLAlchemyError, RuntimeError):
        return _build_failure_result(
            message=(
                "Policy research could not be completed because "
                "the retrieval service encountered an error."
            ),
            retryable=True,
        )

    except ValueError:
        return _build_failure_result(
            message=(
                "Policy research could not be completed because "
                "the search query was invalid."
            )
        )
