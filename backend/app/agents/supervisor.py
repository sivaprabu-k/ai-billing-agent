from sqlalchemy.orm import Session
from langgraph.graph import END, START, StateGraph
from app.agents.state import AgentState
from app.agents.payment_verification import payment_verification_node
from app.agents.policy_research import policy_research_node
from app.agents.billing_analyst import billing_analyst_node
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
    """Route to the first agent in the execution plan."""

    if state.get("guardrail_status") == "blocked":
        return "end"

    current_agent = state.get("current_agent")

    if current_agent == "billing_analyst":
        return "billing_analyst"

    if current_agent == "payment_verification":
        return "payment_verification"

    return "end"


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
    Execute Billing Analyst only after successful
    Policy Research.
    """

    if state.get("workflow_status") == "completed":
        return "billing_analyst"

    return "output_guardrail"


def route_after_billing_analyst(state: AgentState) -> str:
    """Always validate the Billing Analyst's final output."""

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
            "end": END,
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

    # Policy Research -> Billing Analyst or Output Guardrail.
    graph.add_conditional_edges(
        "policy_research",
        route_after_policy_research,
        {
            "billing_analyst": "billing_analyst",
            "output_guardrail": "output_guardrail",
        },
    )

    # Billing Analyst -> Output Guardrail.
    graph.add_conditional_edges(
        "billing_analyst",
        route_after_billing_analyst,
        {
            "output_guardrail": "output_guardrail",
        },
    )

    graph.add_edge("output_guardrail", END)

    return graph.compile()
