from sqlalchemy.orm import Session
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from app.agents.state import AgentState
from app.agents.payment_verification import payment_verification_node
from app.agents.policy_research import policy_research_node
from app.agents.billing_analyst import billing_analyst_node
from app.agents.dispute_context import dispute_context_node
from app.agents.dispute_resolution import dispute_resolution_node
from app.guardrails.input_guardrails import validate_user_query
from app.guardrails.output_guardrails import validate_agent_output
from app.services.human_approval_service import (
    create_approval_request,
    get_approval_by_id,
)


def supervisor_input_node(state: AgentState) -> dict:
    """Validate the incoming user query."""

    query = state.get("query", "")
    guardrail_result = validate_user_query(query)

    if not guardrail_result.allowed:
        return {
            "guardrail_status": "blocked",
            "guardrail_reason": guardrail_result.reason,
            "workflow_status": "blocked",
            "final_response": (
                "Your request cannot be processed: "
                f"{guardrail_result.reason}"
            ),
        }

    return {
        "guardrail_status": "accepted",
        "guardrail_reason": guardrail_result.reason,
        "intent": guardrail_result.category,
        "workflow_status": "processing",
    }


AGENT_PLANS = {
    "general_billing": [
        "billing_analyst",
    ],
    "billing_investigation": [
        "payment_verification",
        "policy_research",
        "billing_analyst",
    ],
    "dispute_investigation": [
        "dispute_context",
        "policy_research",
        "billing_analyst",
        "dispute_resolution",
    ],
}


def supervisor_planning_node(state: AgentState) -> dict:
    """Create a deterministic execution plan."""

    intent = state.get("intent")
    plan = AGENT_PLANS.get(intent)

    if plan is None:
        return {
            "guardrail_status": "blocked",
            "guardrail_reason": "Unsupported billing intent",
            "workflow_status": "blocked",
            "final_response": "Your request cannot be processed.",
            "plan": [],
        }

    return {
        "plan": plan,
        "current_agent": plan[0],
        "workflow_status": "processing",
    }


def supervisor_output_node(state: AgentState) -> dict:
    """Validate the final agent response."""

    output = {
        "final_response": state.get("final_response"),
        "workflow_status": state.get("workflow_status"),
        "evidence": state.get("evidence", []),
    }

    guardrail_result = validate_agent_output(output)

    if not guardrail_result.allowed:
        return {
            "guardrail_status": "blocked",
            "guardrail_reason": guardrail_result.reason,
            "workflow_status": "blocked",
            "final_response": (
                "The generated response could not pass "
                "the output validation checks."
            ),
        }

    return {
        "guardrail_status": "accepted",
    }


def route_after_input(state: AgentState) -> str:
    if state.get("guardrail_status") == "blocked":
        return "end"

    return "plan"


def route_after_planning(state: AgentState) -> str:
    if state.get("guardrail_status") == "blocked":
        return "end"

    current_agent = state.get("current_agent")

    if current_agent == "billing_analyst":
        return "billing_analyst"

    if current_agent == "payment_verification":
        return "payment_verification"

    if current_agent == "dispute_context":
        return "dispute_context"

    return "end"


def route_after_dispute_context(state: AgentState) -> str:
    """Route based on the dispute's related records."""

    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    if state.get("payment_id") is not None:
        return "payment_verification"

    return "policy_research"


def route_after_payment_verification(state: AgentState) -> str:
    if state.get("workflow_status") == "completed":
        return "policy_research"

    return "output_guardrail"


def route_after_policy_research(state: AgentState) -> str:
    """Route dispute investigations to the appropriate next agent."""

    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    plan = state.get("plan", [])

    if "dispute_resolution" in plan:
        if state.get("invoice_id") is None:
            return "dispute_resolution"

    return "billing_analyst"


def route_after_billing_analyst(state: AgentState) -> str:
    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    if "dispute_resolution" in state.get("plan", []):
        return "dispute_resolution"

    return "output_guardrail"


def route_after_dispute_resolution(state: AgentState) -> str:
    """Require human approval for resolve/reject recommendations."""

    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    dispute_result = _get_agent_result(
        state,
        "dispute_resolution",
    )

    if not dispute_result:
        return "output_guardrail"

    recommendation = dispute_result.get("data", {}).get(
        "recommendation"
    )

    if recommendation in {"resolve", "reject"}:
        return "human_approval"

    return "output_guardrail"


def _get_agent_result(
    state: AgentState,
    agent_name: str,
) -> dict | None:
    """Retrieve the latest result from a particular agent."""

    for result in reversed(state.get("agent_results", [])):
        if result.get("agent") == agent_name:
            return result

    return None


def human_approval_node(
    state: AgentState,
    db: Session,
    config: RunnableConfig,
) -> dict:
    """
    Pause the workflow for a human decision.

    The approval decision is always retrieved from the database.
    The resume payload is only used to identify the approval request.
    """

    dispute_result = _get_agent_result(
        state,
        "dispute_resolution",
    )

    if (
        not dispute_result
        or dispute_result.get("status") != "completed"
    ):
        return {
            "workflow_status": "failed",
            "final_response": (
                "Dispute resolution results are unavailable."
            ),
        }

    analysis = dispute_result.get("data", {})
    recommendation = analysis.get("recommendation")

    if recommendation not in {"resolve", "reject"}:
        return {
            "requires_approval": False,
            "workflow_status": "completed",
        }

    dispute_id = state.get("dispute_id")

    if dispute_id is None:
        return {
            "requires_approval": False,
            "workflow_status": "failed",
            "final_response": (
                "The dispute identifier is unavailable. "
                "Human approval could not be created."
            ),
        }

    thread_id = config.get("configurable", {}).get("thread_id")

    if not thread_id:
        return {
            "requires_approval": False,
            "workflow_status": "failed",
            "final_response": (
                "The workflow thread identifier is unavailable."
            ),
        }

    approval_reason = analysis.get(
        "reasoning_summary",
        "Human review is required for this dispute recommendation.",
    )

    # Create once per workflow thread.
    # On resume, the existing approval record is reused.
    approval = create_approval_request(
        db=db,
        thread_id=thread_id,
        dispute_id=dispute_id,
        recommendation=analysis,
        supporting_evidence=state.get("evidence", []),
        approval_reason=approval_reason,
    )

    # Pause execution until a reviewer resumes this workflow.
    resume_payload = interrupt(
        {
            "type": "human_approval_required",
            "approval_id": approval.id,
            "dispute_id": dispute_id,
            "recommendation": recommendation,
            "approval_status": approval.status,
            "message": "Human approval is required.",
        }
    )

    # Never trust the resume payload as the actual decision.
    # Only accept it as an identifier for the persisted request.
    if (
        not isinstance(resume_payload, dict)
        or resume_payload.get("approval_id") != approval.id
    ):
        return {
            "requires_approval": True,
            "approval_id": approval.id,
            "approval_status": approval.status,
            "workflow_status": "requires_approval",
            "final_response": (
                "The approval response could not be verified."
            ),
        }

    # Retrieve the latest persisted reviewer decision.
    approval = get_approval_by_id(
        db=db,
        approval_id=approval.id,
    )

    if approval is None:
        return {
            "requires_approval": True,
            "approval_id": None,
            "approval_status": "Pending",
            "workflow_status": "requires_approval",
            "final_response": (
                "The approval request could not be found."
            ),
        }

    if approval.status == "Pending":
        return {
            "requires_approval": True,
            "approval_id": approval.id,
            "approval_status": approval.status,
            "workflow_status": "requires_approval",
            "final_response": (
                "This dispute recommendation is awaiting "
                "human approval."
            ),
        }

    if approval.status == "Approved":
        return {
            "requires_approval": False,
            "approval_id": approval.id,
            "approval_status": approval.status,
            "approval_required_reason": approval.approval_reason,
            "approval_decision": approval.decision,
            "approval_comment": approval.reviewer_comment,
            "approval_reviewer_id": approval.reviewer_id,
            "approval_reviewer_role": approval.reviewer_role,
            "workflow_status": "completed",
            "final_response": (
                f"The dispute recommendation '{recommendation}' "
                "was approved by an authorized reviewer. "
                "No dispute status was changed automatically."
            ),
        }

    if approval.status == "Rejected":
        return {
            "requires_approval": False,
            "approval_id": approval.id,
            "approval_status": approval.status,
            "approval_decision": approval.decision,
            "approval_comment": approval.reviewer_comment,
            "approval_reviewer_id": approval.reviewer_id,
            "approval_reviewer_role": approval.reviewer_role,
            "workflow_status": "requires_approval",
            "final_response": (
                "The dispute recommendation was rejected "
                "by the human reviewer. Manual review is required."
            ),
        }

    if approval.status == "Requires Changes":
        return {
            "requires_approval": False,
            "approval_id": approval.id,
            "approval_status": approval.status,
            "approval_decision": approval.decision,
            "approval_comment": approval.reviewer_comment,
            "approval_reviewer_id": approval.reviewer_id,
            "approval_reviewer_role": approval.reviewer_role,
            "workflow_status": "requires_approval",
            "final_response": (
                "The reviewer requested changes to the dispute "
                "recommendation. Further manual review is required."
            ),
        }

    return {
        "requires_approval": True,
        "approval_id": approval.id,
        "approval_status": approval.status,
        "workflow_status": "requires_approval",
        "final_response": "The approval status is not recognized.",
    }


def build_supervisor_graph(
    db: Session,
    checkpointer=None,
):
    """
    Build the Supervisor graph using the request-scoped
    SQLAlchemy session and PostgreSQL checkpointer.
    """

    graph = StateGraph(AgentState)

    # Supervisor nodes.
    graph.add_node("input_guardrail", supervisor_input_node)
    graph.add_node("planning", supervisor_planning_node)

    # Dispute Context Agent.
    graph.add_node(
        "dispute_context",
        lambda state: dispute_context_node(state, db),
    )

    # Payment Verification Agent.
    graph.add_node(
        "payment_verification",
        lambda state: payment_verification_node(state, db),
    )

    # Policy Research Agent.
    graph.add_node(
        "policy_research",
        lambda state: policy_research_node(state, db),
    )

    # Billing Analyst Agent.
    graph.add_node(
        "billing_analyst",
        lambda state: billing_analyst_node(state, db),
    )

    # Dispute Resolution Agent.
    graph.add_node(
        "dispute_resolution",
        lambda state: dispute_resolution_node(state, db),
    )

    # Human-in-the-Loop approval.
    graph.add_node(
        "human_approval",
        lambda state, config: human_approval_node(
            state,
            db,
            config,
        ),
    )

    # Output validation.
    graph.add_node("output_guardrail", supervisor_output_node)

    # Initial workflow.
    graph.add_edge(START, "input_guardrail")

    # Input guardrail routing.
    graph.add_conditional_edges(
        "input_guardrail",
        route_after_input,
        {
            "plan": "planning",
            "end": END,
        },
    )

    # Planning routing.
    graph.add_conditional_edges(
        "planning",
        route_after_planning,
        {
            "billing_analyst": "billing_analyst",
            "payment_verification": "payment_verification",
            "dispute_context": "dispute_context",
            "end": END,
        },
    )

    # Dispute Context -> Payment Verification or Policy Research.
    graph.add_conditional_edges(
        "dispute_context",
        route_after_dispute_context,
        {
            "payment_verification": "payment_verification",
            "policy_research": "policy_research",
            "output_guardrail": "output_guardrail",
        },
    )

    # Payment Verification -> Policy Research or Output Guardrail.
    graph.add_conditional_edges(
        "payment_verification",
        route_after_payment_verification,
        {
            "policy_research": "policy_research",
            "output_guardrail": "output_guardrail",
        },
    )

    # Policy Research -> Billing Analyst, Dispute Resolution,
    # or Output Guardrail.
    graph.add_conditional_edges(
        "policy_research",
        route_after_policy_research,
        {
            "billing_analyst": "billing_analyst",
            "dispute_resolution": "dispute_resolution",
            "output_guardrail": "output_guardrail",
        },
    )

    # Billing Analyst -> Dispute Resolution or Output Guardrail.
    graph.add_conditional_edges(
        "billing_analyst",
        route_after_billing_analyst,
        {
            "dispute_resolution": "dispute_resolution",
            "output_guardrail": "output_guardrail",
        },
    )

    # Dispute Resolution -> Human Approval or Output Guardrail.
    graph.add_conditional_edges(
        "dispute_resolution",
        route_after_dispute_resolution,
        {
            "human_approval": "human_approval",
            "output_guardrail": "output_guardrail",
        },
    )

    # Human Approval -> Output Guardrail.
    graph.add_edge("human_approval", "output_guardrail")

    # Final output validation.
    graph.add_edge("output_guardrail", END)

    return graph.compile(checkpointer=checkpointer)
