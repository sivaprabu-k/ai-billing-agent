from uuid import uuid4
from datetime import date
from decimal import Decimal
import pytest
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from app.agents.state import AgentState
from app.agents.supervisor import human_approval_node
from app.models import Customer, Invoice, HumanApproval
from app.schemas import DisputeCreate
from app.services.dispute_service import create_dispute
from app.services.human_approval_service import (
    get_pending_approvals,
    process_approval_decision,
)
from types import SimpleNamespace
from unittest.mock import patch
from app.models import HumanApproval


def create_hitl_test_dispute(db_session, created_by):
    customer = Customer(
        customer_code=f"CUS-{uuid4().hex[:8]}",
        name="HITL Test Customer",
        email=f"hitl.{uuid4().hex}@test.com",
        plan="Premium",
        status="Active",
    )

    db_session.add(customer)
    db_session.flush()

    invoice = Invoice(
        customer_id=customer.id,
        invoice_number=f"INV-2026-HITL-{uuid4().hex[:8]}",
        invoice_date=date(2026, 12, 1),
        total_amount=Decimal("1180.00"),
        subtotal=Decimal("1180.00"),
        tax_amount=Decimal("0.00"),
        status="Issued",
    )

    db_session.add(invoice)
    db_session.flush()

    dispute_data = DisputeCreate(
        invoice_id=invoice.id,
        dispute_type="Incorrect Amount",
        description="Testing human approval workflow.",
        disputed_amount="500.00",
    )

    dispute = create_dispute(
        db=db_session,
        dispute_data=dispute_data,
        created_by=created_by,
    )

    return dispute


def build_hitl_test_graph(db_session):
    graph = StateGraph(AgentState)

    graph.add_node(
        "human_approval",
        lambda state, config: human_approval_node(
            state,
            db_session,
            config,
        ),
    )

    graph.add_edge(START, "human_approval")
    graph.add_edge("human_approval", END)

    return graph.compile(checkpointer=MemorySaver())


def create_hitl_test_state(dispute_id):
    return {
        "query": "Investigate this dispute.",
        "dispute_id": dispute_id,
        "agent_results": [
            {
                "agent": "dispute_resolution",
                "status": "completed",
                "data": {
                    "recommendation": "resolve",
                    "confidence": 0.90,
                    "reasoning_summary": (
                        "The available evidence supports resolving "
                        "this dispute."
                    ),
                    "evidence_references": [],
                },
            }
        ],
        "evidence": [],
        "errors": [],
        "workflow_status": "processing",
    }


@pytest.mark.parametrize(
    "decision,expected_status,expected_workflow_status",
    [
        ("approve", "Approved", "completed"),
        ("reject", "Rejected", "requires_approval"),
        ("request_changes", "Requires Changes", "requires_approval"),
    ],
)
def test_human_approval_pause_and_resume(
    db_session,
    authenticated_users,
    decision,
    expected_status,
    expected_workflow_status,
):
    reviewer = authenticated_users["admin"]["user"]

    dispute = create_hitl_test_dispute(
        db_session,
        reviewer.id,
    )

    graph = build_hitl_test_graph(db_session)

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    initial_state = create_hitl_test_state(dispute.id)

    # First invocation: workflow should pause for approval.
    paused_result = graph.invoke(
        initial_state,
        config=config,
    )

    assert "__interrupt__" in paused_result
    assert len(paused_result["__interrupt__"]) == 1

    # Verify that a Pending approval was persisted.
    pending_approvals = get_pending_approvals(db_session)

    approval = next(
        item
        for item in pending_approvals
        if item.thread_id == thread_id
    )

    assert approval.status == "Pending"
    assert approval.dispute_id == dispute.id

    # Process the reviewer's decision.
    processed_approval = process_approval_decision(
        db=db_session,
        approval_id=approval.id,
        reviewer_id=reviewer.id,
        reviewer_role="Admin",
        decision=decision,
        reviewer_comment="HITL workflow test decision.",
    )

    assert processed_approval.status == expected_status
    assert processed_approval.decision == decision
    assert processed_approval.reviewer_id == reviewer.id

    # Resume the same workflow using the same thread ID.
    resumed_result = graph.invoke(
        Command(
            resume={
                "approval_id": approval.id,
            }
        ),
        config=config,
    )

    assert "__interrupt__" not in resumed_result
    assert resumed_result["approval_status"] == expected_status
    assert resumed_result["approval_decision"] == decision
    assert resumed_result["workflow_status"] == expected_workflow_status

    # Human approval must not automatically change dispute status.
    db_session.refresh(dispute)

    assert dispute.status == "Open"

    # Verify the persisted approval record.
    db_session.refresh(approval)

    assert approval.status == expected_status
    assert approval.decision == decision
    assert approval.reviewer_id == reviewer.id
    assert approval.reviewer_role == "Admin"
    assert approval.reviewer_comment == "HITL workflow test decision."


def test_human_approval_creates_only_one_request_per_thread(
    db_session,
    authenticated_users,
):
    reviewer = authenticated_users["admin"]["user"]

    dispute = create_hitl_test_dispute(
        db_session,
        reviewer.id,
    )

    graph = build_hitl_test_graph(db_session)

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    initial_state = create_hitl_test_state(dispute.id)

    first_result = graph.invoke(
        initial_state,
        config=config,
    )

    assert "__interrupt__" in first_result

    first_approval = db_session.query(HumanApproval).filter_by(
        thread_id=thread_id
    ).one()

    # Replaying the same interrupted workflow should reuse its approval.
    second_result = graph.invoke(
        Command(
            resume={
                "approval_id": first_approval.id,
            }
        ),
        config=config,
    )

    assert "__interrupt__" not in second_result

    approvals = (
        db_session.query(HumanApproval)
        .filter_by(thread_id=thread_id)
        .all()
    )

    assert len(approvals) == 1
    assert approvals[0].id == first_approval.id


def test_human_approval_api_pause_and_resume(
    client,
    db_session,
    authenticated_users,
    postgres_test_checkpointer,
):
    reviewer = authenticated_users["admin"]["user"]
    headers = authenticated_users["admin"]["headers"]

    # Create the dispute using the existing test helper.
    dispute = create_hitl_test_dispute(
        db_session,
        reviewer.id,
    )

    def mock_dispute_context(state, db):
        return {
            "agent_results": [
                {
                    "agent": "dispute_context",
                    "status": "completed",
                    "summary": "Dispute context retrieved.",
                    "data": {
                        "dispute_id": dispute.id,
                        "invoice_id": dispute.invoice_id,
                    },
                }
            ],
            "invoice_id": dispute.invoice_id,
            "workflow_status": "completed",
        }

    def mock_policy_research(state, db):
        return {
            "agent_results": [
                {
                    "agent": "policy_research",
                    "status": "completed",
                    "summary": "Policy research completed.",
                    "data": {
                        "retrieved_count": 0,
                    },
                }
            ],
            "workflow_status": "completed",
        }

    def mock_billing_analyst(state, db):
        return {
            "agent_results": [
                {
                    "agent": "billing_analyst",
                    "status": "completed",
                    "summary": "Billing analysis completed.",
                    "data": {
                        "invoice_id": dispute.invoice_id,
                    },
                }
            ],
            "workflow_status": "completed",
        }

    def mock_dispute_resolution(state, db):
        return {
            "agent_results": [
                {
                    "agent": "dispute_resolution",
                    "status": "completed",
                    "summary": "Dispute recommendation generated.",
                    "data": {
                        "recommendation": "resolve",
                        "confidence": 0.90,
                        "reasoning_summary": (
                            "The available evidence supports "
                            "resolving this dispute."
                        ),
                        "evidence_references": [],
                    },
                }
            ],
            "workflow_status": "completed",
        }

    guardrail_result = SimpleNamespace(
        allowed=True,
        reason="Valid dispute investigation request.",
        category="dispute_investigation",
    )

    with (
        patch(
            "app.agents.supervisor.validate_user_query",
            return_value=guardrail_result,
        ),
        patch(
            "app.agents.supervisor.dispute_context_node",
            side_effect=mock_dispute_context,
        ),
        patch(
            "app.agents.supervisor.policy_research_node",
            side_effect=mock_policy_research,
        ),
        patch(
            "app.agents.supervisor.billing_analyst_node",
            side_effect=mock_billing_analyst,
        ),
        patch(
            "app.agents.supervisor.dispute_resolution_node",
            side_effect=mock_dispute_resolution,
        ),
    ):

        agent_response = client.post(
            "/api/v1/agent/query",
            headers=headers,
            json={
                "query": "Investigate this dispute and recommend a resolution.",
                "dispute_id": dispute.id,
            },
        )
        print("Agent API status:", agent_response.status_code)
        print("Agent API response:", agent_response.json())

        assert agent_response.status_code == 202

        agent_data = agent_response.json()

        assert agent_data["status"] is True

        agent_result = agent_data["data"]

        assert agent_result["workflow_status"] == "awaiting_approval"
        assert agent_result["approval_required"] is True
        assert agent_result["approval_id"] is not None

        approval_id = agent_result["approval_id"]

        pending_response = client.get(
            "/api/v1/human-approvals/",
            headers=headers,
        )

        assert pending_response.status_code == 200

        pending_data = pending_response.json()

        assert pending_data["status"] is True

        approval = next(
            item
            for item in pending_data["data"]
            if item["id"] == approval_id
        )

        assert approval["status"] == "Pending"
        assert approval["dispute_id"] == dispute.id

        decision_response = client.patch(
            f"/api/v1/human-approvals/{approval_id}/decision",
            headers=headers,
            json={
                "decision": "approve",
                "reviewer_comment": (
                    "Approved during API integration testing."
                ),
            },
        )

        assert decision_response.status_code == 200

        decision_data = decision_response.json()

        assert decision_data["status"] is True

        decision_result = decision_data["data"]

        # Verify the persisted reviewer decision.
        processed_approval = decision_result["approval"]

        assert processed_approval["id"] == approval_id
        assert processed_approval["status"] == "Approved"
        assert processed_approval["decision"] == "approve"
        assert processed_approval["reviewer_id"] == reviewer.id
        assert processed_approval["reviewer_role"] == "Admin"

        workflow_result = decision_result["workflow"]

        assert workflow_result["workflow_status"] == "completed"
        assert workflow_result["approval_status"] == "Approved"
        assert workflow_result["approval_decision"] == "approve"
        assert workflow_result["approval_reviewer_id"] == reviewer.id

        assert (
            "No dispute status was changed automatically."
            in workflow_result["final_response"]
        )

        db_session.refresh(dispute)

        assert dispute.status == "Open"

        db_session.refresh(
            db_session.get(HumanApproval, approval_id)
        )

        final_approval = db_session.get(
            HumanApproval,
            approval_id,
        )

        assert final_approval is not None

        db_session.refresh(final_approval)

        assert final_approval.status == "Approved"
        assert final_approval.decision == "approve"
        assert final_approval.reviewer_id == reviewer.id
        assert final_approval.reviewer_comment == (
            "Approved during API integration testing."
        )