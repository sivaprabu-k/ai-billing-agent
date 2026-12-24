from uuid import uuid4
from sqlalchemy.orm import Session
from app.agents.supervisor import build_supervisor_graph
from app.agents.state import AgentState


def run_agent_query(
    db: Session,
    query: str,
    principal_type: str,
    user_id: int | None = None,
    user_role: str | None = None,
    customer_id: int | None = None,
    invoice_id: int | None = None,
    payment_id: int | None = None,
) -> dict:
    """
    Execute the Supervisor workflow for an authenticated user.

    Authentication information is supplied by the trusted
    application layer, never by the LLM or request body.
    """

    # Construct initial workflow state.
    initial_state: AgentState = {
        "request_id": str(uuid4()),
        "principal_type": principal_type,
        "query": query,
        "agent_results": [],
        "evidence": [],
        "errors": [],
        "retry_count": 0,
        "workflow_status": "processing",
    }

    # Include applicable authenticated identity.
    if user_id is not None:
        initial_state["user_id"] = user_id

    if user_role is not None:
        initial_state["user_role"] = user_role

    if customer_id is not None:
        initial_state["customer_id"] = customer_id

    # Include optional billing identifiers.
    if invoice_id is not None:
        initial_state["invoice_id"] = invoice_id

    if payment_id is not None:
        initial_state["payment_id"] = payment_id

    # Build and execute the Supervisor graph.
    graph = build_supervisor_graph(db)

    result = graph.invoke(initial_state)

    return result
