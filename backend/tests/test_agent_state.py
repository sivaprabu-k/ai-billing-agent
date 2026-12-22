from app.agents.state import AgentState


def test_agent_state_accepts_initial_request():
    state: AgentState = {
        "request_id": "test-request-001",
        "user_id": 1,
        "user_role": "Billing Staff",
        "query": "Investigate payment failure",
        "workflow_status": "started",
    }

    assert state["user_id"] == 1
    assert state["user_role"] == "Billing Staff"
    assert state["query"] == "Investigate payment failure"


def test_agent_state_supports_optional_billing_entities():
    state: AgentState = {
        "request_id": "test-request-002",
        "query": "Investigate invoice",
        "customer_id": 1,
        "invoice_id": 10,
        "payment_id": None,
    }

    assert state["customer_id"] == 1
    assert state["invoice_id"] == 10
    assert state["payment_id"] is None


def test_agent_state_supports_agent_results():
    state: AgentState = {
        "agent_results": [
            {
                "agent": "payment_verification",
                "status": "completed",
                "summary": "Payment verified",
                "data": {"payment_id": 10},
            }
        ]
    }

    assert len(state["agent_results"]) == 1
    assert state["agent_results"][0]["status"] == "completed"


def test_agent_state_supports_errors():
    state: AgentState = {
        "errors": [
            {
                "agent": "policy_research",
                "error_type": "RetrievalError",
                "message": "Policy retrieval failed",
                "retryable": True,
            }
        ]
    }

    assert state["errors"][0]["retryable"] is True


def test_agent_state_supports_human_approval():
    state: AgentState = {
        "requires_approval": True,
        "approval_status": "pending",
    }

    assert state["requires_approval"] is True
    assert state["approval_status"] == "pending"
