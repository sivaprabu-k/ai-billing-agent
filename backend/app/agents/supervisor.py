from sqlalchemy.orm import Session
from langgraph.graph import END, START, StateGraph
from app.agents.state import AgentState
from app.agents.payment_verification import payment_verification_node
from app.agents.policy_research import policy_research_node
from app.agents.billing_analyst import billing_analyst_node
from app.agents.dispute_context import dispute_context_node
from app.agents.dispute_resolution import dispute_resolution_node
from app.guardrails.input_guardrails import validate_user_query
from app.guardrails.output_guardrails import validate_agent_output


def supervisor_input_node(state: AgentState) -> dict:
    """
    Validate the incoming user query before
    allowing the Supervisor to plan agent execution.
    """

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
    """
    Create a deterministic execution plan based on
    the intent classified by the input guardrails.
    """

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
    """
    Validate the final agent response before
    returning it to the user.
    """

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
    """Route requests based on input guardrail results."""

    if state.get("guardrail_status") == "blocked":
        return "end"

    return "plan"


def route_after_planning(state: AgentState) -> str:
    """Route to the first agent in the execution plan."""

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
    """
    Route based on the dispute's related records.

    Payment verification is required only when
    the dispute references a payment.
    """

    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    if state.get("payment_id") is not None:
        return "payment_verification"

    return "policy_research"


def route_after_payment_verification(state: AgentState) -> str:
    """
    Execute Policy Research only after successful
    Payment Verification.
    """

    if state.get("workflow_status") == "completed":
        return "policy_research"

    return "output_guardrail"


def route_after_policy_research(state: AgentState) -> str:
    """
    For dispute investigations, skip Billing Analyst
    when invoice context is unavailable.

    Other billing investigations continue to Billing Analyst.
    """

    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    plan = state.get("plan", [])

    if "dispute_resolution" in plan:
        if state.get("invoice_id") is None:
            return "dispute_resolution"

    return "billing_analyst"


def route_after_billing_analyst(state: AgentState) -> str:
    """
    Dispute investigations continue to Dispute Resolution
    after successful billing analysis.

    Other workflows proceed to output validation.
    """

    if state.get("workflow_status") != "completed":
        return "output_guardrail"

    if "dispute_resolution" in state.get("plan", []):
        return "dispute_resolution"

    return "output_guardrail"


def route_after_dispute_resolution(state: AgentState) -> str:
    """Always validate the Dispute Resolution output."""

    return "output_guardrail"


def build_supervisor_graph(db: Session):
    """
    Build the Supervisor graph using the request-scoped
    SQLAlchemy database session.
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

    # Dispute Resolution -> Output Guardrail.
    graph.add_conditional_edges(
        "dispute_resolution",
        route_after_dispute_resolution,
        {
            "output_guardrail": "output_guardrail",
        },
    )

    # Final output validation.
    graph.add_edge("output_guardrail", END)

    return graph.compile()
