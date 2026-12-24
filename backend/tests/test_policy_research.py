from unittest.mock import MagicMock, patch
import pytest
from sqlalchemy.exc import SQLAlchemyError
from app.agents.policy_research import policy_research_node


@pytest.fixture
def mock_db():
    return MagicMock()


@pytest.fixture
def policy_state():
    return {
        "request_id": "test-policy-001",
        "query": "What is the refund policy?",
        "intent": "billing_investigation",
    }


def make_policy_chunk():
    return {
        "chunk_id": 101,
        "document_id": 10,
        "document_name": "Refund Policy",
        "category": "Refund",
        "content": "Customers can request a refund within 30 days.",
        "page_number": 2,
        "chunk_index": 0,
        "metadata": {"source": "policy_document"},
        "relevance_score": 0.95,
        "rrf_score": 0.032,
    }


def test_policy_research_success(mock_db, policy_state):
    chunks = [make_policy_chunk()]

    with patch(
        "app.agents.policy_research.retrieve_hybrid_policy_chunks",
        return_value=chunks,
    ) as mock_retrieval:

        result = policy_research_node(policy_state, mock_db)

    mock_retrieval.assert_called_once_with(
        db=mock_db,
        query="What is the refund policy?",
        top_k=5,
        candidate_k=20,
    )

    assert result["workflow_status"] == "completed"
    assert result["current_agent"] == "policy_research"

    agent_result = result["agent_results"][0]

    assert agent_result["agent"] == "policy_research"
    assert agent_result["status"] == "completed"
    assert agent_result["data"]["retrieved_count"] == 1

    evidence = result["evidence"][0]

    assert evidence["source"] == "policy"
    assert evidence["source_id"] == 101
    assert "Customers can request a refund within 30 days." in evidence["content"]
    assert evidence["relevance_score"] == 0.95


def test_policy_research_no_results(mock_db, policy_state):
    with patch(
        "app.agents.policy_research.retrieve_hybrid_policy_chunks",
        return_value=[],
    ):
        result = policy_research_node(policy_state, mock_db)

    assert result["workflow_status"] == "completed"
    assert result["current_agent"] == "policy_research"
    assert result["agent_results"][0]["status"] == "completed"
    assert result["agent_results"][0]["data"]["retrieved_count"] == 0
    assert result["agent_results"][0]["data"]["policies"] == []
    assert "no relevant policy documents" in result["final_response"].lower()
    assert "evidence" not in result


def test_policy_research_database_failure(mock_db, policy_state):
    with patch(
        "app.agents.policy_research.retrieve_hybrid_policy_chunks",
        side_effect=SQLAlchemyError("Database unavailable"),
    ):
        result = policy_research_node(policy_state, mock_db)

    assert result["workflow_status"] == "failed"
    assert result["current_agent"] == "policy_research"
    assert result["agent_results"][0]["status"] == "failed"
    assert result["errors"][0]["agent"] == "policy_research"
    assert result["errors"][0]["retryable"] is True


def test_policy_research_runtime_failure(mock_db, policy_state):
    with patch(
        "app.agents.policy_research.retrieve_hybrid_policy_chunks",
        side_effect=RuntimeError("Embedding service unavailable"),
    ):
        result = policy_research_node(policy_state, mock_db)

    assert result["workflow_status"] == "failed"
    assert result["errors"][0]["retryable"] is True


def test_policy_research_invalid_query(mock_db):
    state = {
        "query": "   ",
        "intent": "billing_investigation",
    }

    with patch(
        "app.agents.policy_research.retrieve_hybrid_policy_chunks"
    ) as mock_retrieval:
        result = policy_research_node(state, mock_db)

    mock_retrieval.assert_not_called()

    assert result["workflow_status"] == "failed"
    assert result["agent_results"][0]["status"] == "failed"
    assert result["errors"][0]["retryable"] is False


def test_policy_research_invalid_retrieval_query(mock_db, policy_state):
    with patch(
        "app.agents.policy_research.retrieve_hybrid_policy_chunks",
        side_effect=ValueError("Invalid retrieval query"),
    ):
        result = policy_research_node(policy_state, mock_db)

    assert result["workflow_status"] == "failed"
    assert result["errors"][0]["retryable"] is False
