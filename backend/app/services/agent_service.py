from uuid import uuid4
from sqlalchemy.orm import Session
from app.agents.supervisor import build_supervisor_graph
from app.agents.state import AgentState
from langgraph.types import Command


def run_agent_query(
    db: Session,
    checkpointer,
    query: str,
    principal_type: str,
    user_id: int | None = None,
    user_role: str | None = None,
    customer_id: int | None = None,
    invoice_id: int | None = None,
    payment_id: int | None = None,
    dispute_id: int | None = None,
) -> dict:
    """
    Execute the Supervisor workflow for an authenticated user.

    Authentication information is supplied by the trusted
    application layer, never by the LLM or request body.
    """

    request_id = str(uuid4())

    initial_state: AgentState = {
        "request_id": request_id,
        "principal_type": principal_type,
        "query": query,
        "agent_results": [],
        "evidence": [],
        "errors": [],
        "retry_count": 0,
        "workflow_status": "processing",
    }

    if user_id is not None:
        initial_state["user_id"] = user_id

    if user_role is not None:
        initial_state["user_role"] = user_role

    if customer_id is not None:
        initial_state["customer_id"] = customer_id

    if invoice_id is not None:
        initial_state["invoice_id"] = invoice_id

    if payment_id is not None:
        initial_state["payment_id"] = payment_id

    if dispute_id is not None:
        initial_state["dispute_id"] = dispute_id

    graph = build_supervisor_graph(
        db=db,
        checkpointer=checkpointer,
    )

    config = {
        "configurable": {
            "thread_id": request_id,
        }
    }

    result = graph.invoke(
        initial_state,
        config=config,
    )

    return result

def resume_agent_workflow(
    db: Session,
    checkpointer,
    thread_id: str,
    approval_id: int,
) -> dict:
    """
    Resume a paused Supervisor workflow after a human
    reviewer has submitted an approval decision.
    """

    graph = build_supervisor_graph(
        db=db,
        checkpointer=checkpointer,
    )

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    result = graph.invoke(
        Command(
            resume={
                "approval_id": approval_id,
            }
        ),
        config=config,
    )

    return result