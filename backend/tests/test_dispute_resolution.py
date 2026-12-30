import json
from unittest.mock import MagicMock, patch
import pytest
from app.agents.dispute_resolution import dispute_resolution_node


@pytest.fixture
def dispute_state():
    return {
        "query": "Please investigate my billing dispute.",
        "principal_type": "customer",
        "customer_id": 1,
        "dispute_id": 10,
        "invoice_id": 20,
        "payment_id": 30,
        "plan": [
            "dispute_context",
            "policy_research",
            "billing_analyst",
            "dispute_resolution",
        ],
        "workflow_status": "processing",
        "agent_results": [
            {
                "agent": "dispute_context",
                "status": "completed",
                "summary": "Dispute retrieved.",
                "data": {"dispute_id": 10},
            },
            {
                "agent": "payment_verification",
                "status": "completed",
                "summary": "Payment verified.",
                "data": {"payment_id": 30},
            },
            {
                "agent": "policy_research",
                "status": "completed",
                "summary": "Relevant billing policy retrieved.",
                "data": {},
            },
            {
                "agent": "billing_analyst",
                "status": "completed",
                "summary": "Billing analysis completed.",
                "data": {"invoice_id": 20},
            },
        ],
        "evidence": [
            {
                "source": "dispute",
                "source_id": 10,
                "content": "Customer reported a duplicate charge.",
                "relevance_score": None,
            },
            {
                "source": "invoice",
                "source_id": 20,
                "content": "Invoice amount is 500.",
                "relevance_score": None,
            },
            {
                "source": "payment",
                "source_id": 30,
                "content": "Payment was successful.",
                "relevance_score": None,
            },
            {
                "source": "policy",
                "source_id": "policy-1",
                "content": "Duplicate charges must be investigated.",
                "relevance_score": 0.95,
            },
        ],
    }


@pytest.fixture
def valid_model_response():
    return {
        "recommendation": "resolve",
        "confidence": 0.92,
        "reasoning_summary": (
            "The supplied evidence supports the customer's dispute."
        ),
        "supporting_evidence": [
            {
                "source": "dispute",
                "source_id": "10",
            },
            {
                "source": "policy",
                "source_id": "policy-1",
            },
        ],
        "missing_information": [],
    }


def mock_gemini_response(response_data):
    mock_response = MagicMock()
    mock_response.text = json.dumps(response_data)

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    return mock_client


def test_dispute_resolution_recommends_resolve(
    dispute_state,
    valid_model_response,
):
    mock_client = mock_gemini_response(valid_model_response)

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, MagicMock())

    agent_result = result["agent_results"][0]

    assert result["workflow_status"] == "completed"
    assert agent_result["status"] == "completed"
    assert agent_result["data"]["recommendation"] == "resolve"
    assert agent_result["data"]["confidence"] == 0.92


def test_dispute_resolution_recommends_reject(
    dispute_state,
    valid_model_response,
):
    valid_model_response["recommendation"] = "reject"

    mock_client = mock_gemini_response(valid_model_response)

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert (
        result["agent_results"][0]["data"]["recommendation"]
        == "reject"
    )


def test_dispute_resolution_recommends_manual_review(
    dispute_state,
    valid_model_response,
):
    valid_model_response["recommendation"] = "requires_manual_review"
    valid_model_response["confidence"] = 0.65
    valid_model_response["supporting_evidence"] = []
    valid_model_response["missing_information"] = [
        "Original transaction receipt",
    ]

    mock_client = mock_gemini_response(valid_model_response)

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert result["workflow_status"] == "completed"
    assert (
        result["agent_results"][0]["data"]["recommendation"]
        == "requires_manual_review"
    )


def test_dispute_resolution_rejects_invalid_recommendation(
    dispute_state,
    valid_model_response,
):
    valid_model_response["recommendation"] = "automatically_refund"

    mock_client = mock_gemini_response(valid_model_response)

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert result["workflow_status"] == "failed"
    assert result["agent_results"][0]["status"] == "failed"


def test_dispute_resolution_rejects_invalid_evidence_reference(
    dispute_state,
    valid_model_response,
):
    valid_model_response["supporting_evidence"] = [
        {
            "source": "payment",
            "source_id": "9999",
        }
    ]

    mock_client = mock_gemini_response(valid_model_response)

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert result["workflow_status"] == "failed"


@pytest.mark.parametrize(
    "confidence",
    [-0.1, 1.1, "high", True, None],
)
def test_dispute_resolution_rejects_invalid_confidence(
    dispute_state,
    valid_model_response,
    confidence,
):
    valid_model_response["confidence"] = confidence

    mock_client = mock_gemini_response(valid_model_response)

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert result["workflow_status"] == "failed"


def test_dispute_resolution_requires_policy_research(
    dispute_state,
):
    dispute_state["agent_results"] = [
        result
        for result in dispute_state["agent_results"]
        if result["agent"] != "policy_research"
    ]

    with patch(
        "app.agents.dispute_resolution._get_client"
    ) as mock_get_client:
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert result["workflow_status"] == "failed"
    mock_get_client.assert_not_called()


def test_dispute_resolution_requires_billing_analysis(
    dispute_state,
):
    dispute_state["agent_results"] = [
        result
        for result in dispute_state["agent_results"]
        if result["agent"] != "billing_analyst"
    ]

    with patch(
        "app.agents.dispute_resolution._get_client"
    ) as mock_get_client:
        result = dispute_resolution_node(dispute_state, MagicMock())

    assert result["workflow_status"] == "failed"
    mock_get_client.assert_not_called()


def test_dispute_resolution_without_invoice_requires_manual_review(
    dispute_state,
):
    dispute_state["invoice_id"] = None
    dispute_state["payment_id"] = None

    mock_db = MagicMock()

    with patch(
        "app.agents.dispute_resolution._get_client"
    ) as mock_get_client:
        result = dispute_resolution_node(dispute_state, mock_db)

    agent_result = result["agent_results"][0]

    assert result["workflow_status"] == "completed"
    assert (
        agent_result["data"]["recommendation"]
        == "requires_manual_review"
    )
    mock_get_client.assert_not_called()
    mock_db.query.assert_not_called()


def test_dispute_resolution_does_not_modify_database(
    dispute_state,
    valid_model_response,
):
    mock_client = mock_gemini_response(valid_model_response)
    mock_db = MagicMock()

    with patch(
        "app.agents.dispute_resolution._get_client",
        return_value=mock_client,
    ):
        result = dispute_resolution_node(dispute_state, mock_db)

    assert result["workflow_status"] == "completed"
    mock_db.add.assert_not_called()
    mock_db.commit.assert_not_called()
    mock_db.flush.assert_not_called()
    mock_db.delete.assert_not_called()
