from sqlalchemy.orm import Session
from langgraph.graph import END, START, StateGraph
from app.agents.state import AgentState
from app.agents.payment_verification import payment_verification_node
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
    """
    Route to implemented agents only.

    Other agents remain planned until their implementations
    are integrated into the Supervisor.
    """

    if state.get("guardrail_status") == "blocked":
        return "end"

    if state.get("current_agent") == "payment_verification":
        return "payment_verification"

    return "end"


def build_supervisor_graph(db: Session):
    """
    Build the Supervisor graph using the request-scoped
    SQLAlchemy database session.

    The session is captured by the payment agent node.
    It is not stored inside AgentState.
    """

    graph = StateGraph(AgentState)

    # Register Supervisor nodes.
    graph.add_node("input_guardrail", supervisor_input_node)
    graph.add_node("planning", supervisor_planning_node)

    # Register Payment Verification Agent.
    graph.add_node(
        "payment_verification",
        lambda state: payment_verification_node(state, db),
    )

    # Register final output validation.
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

    # Supervisor planning routing.
    graph.add_conditional_edges(
        "planning",
        route_after_planning,
        {
            "payment_verification": "payment_verification",
            "end": END,
        },
    )

    # Validate the Payment Verification Agent's response.
    graph.add_edge(
        "payment_verification",
        "output_guardrail",
    )

    graph.add_edge("output_guardrail", END)

    return graph.compile()
