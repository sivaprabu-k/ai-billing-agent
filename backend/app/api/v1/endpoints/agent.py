from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from app.api.dependencies import (
    AuthenticatedPrincipal,
    get_current_principal,
)
from app.db.database import get_db
from app.schemas import AgentQueryRequest
from app.services.agent_service import run_agent_query
from app.utils.response import global_response_format


router = APIRouter(
    prefix="/agent",
    tags=["AI Agent"],
)


@router.post(
    "/query",
    status_code=status.HTTP_200_OK,
)
def run_agent_query_endpoint(
    request: AgentQueryRequest,
    http_request: Request,
    principal: AuthenticatedPrincipal = Depends(
        get_current_principal
    ),
    db: Session = Depends(get_db),
):
    """
    Execute an AI billing query for an authenticated
    staff member or customer.
    """

    try:
        # Execute the Supervisor using trusted identity
        # resolved by the authentication dependency.
        result = run_agent_query(
            db=db,
            checkpointer=http_request.app.state.checkpointer,
            query=request.query,
            principal_type=principal.principal_type,
            user_id=principal.user_id,
            user_role=principal.user_role,
            customer_id=principal.customer_id,
            invoice_id=request.invoice_id,
            payment_id=request.payment_id,
            dispute_id=request.dispute_id,
        )

        workflow_status = result.get(
            "workflow_status",
            "failed",
        )

        plan = result.get("plan", [])
        agent_results = result.get("agent_results", [])

        executed_agents = {
            agent_result.get("agent")
            for agent_result in agent_results
        }

        pending_agents = [
            agent_name
            for agent_name in plan
            if agent_name not in executed_agents
        ]

        message = "Agent workflow processed successfully."
        http_status = status.HTTP_200_OK
        success = True

        # Detect a LangGraph workflow paused for human approval.
        interrupts = result.get("__interrupt__", [])

        if interrupts:
            interrupt_value = interrupts[0].value

            if (
                isinstance(interrupt_value, dict)
                and interrupt_value.get("type")
                == "human_approval_required"
            ):
                workflow_status = "awaiting_approval"
                message = (
                    "Dispute recommendation is awaiting human approval."
                )
                http_status = status.HTTP_202_ACCEPTED
                success = True

                approval_data = {
                    "approval_required": True,
                    "approval_id": interrupt_value.get("approval_id"),
                    "approval_reason": interrupt_value.get(
                        "approval_reason"
                    ),
                    "recommendation": interrupt_value.get(
                        "recommendation"
                    ),
                }
            else:
                workflow_status = "failed"
                message = (
                    "The workflow was interrupted unexpectedly."
                )
                http_status = status.HTTP_503_SERVICE_UNAVAILABLE
                success = False
                approval_data = {
                    "approval_required": False,
                }

        else:
            approval_data = {
                "approval_required": False,
            }

            # Detect plans containing agents that are not
            # integrated into the current Supervisor graph.
            if workflow_status == "completed" and pending_agents:
                if agent_results:
                    workflow_status = "partial"
                    message = (
                        "The implemented agent steps completed, "
                        "but additional planned agents are not "
                        "yet available."
                    )
                    http_status = status.HTTP_206_PARTIAL_CONTENT
                    success = False
                else:
                    workflow_status = "failed"
                    message = (
                        "The requested workflow requires agents "
                        "that have not yet been implemented."
                    )
                    http_status = status.HTTP_501_NOT_IMPLEMENTED
                    success = False

            elif workflow_status == "processing":
                workflow_status = "failed"
                message = (
                    "The requested workflow could not be completed "
                    "because its required agent is not implemented."
                )
                http_status = status.HTTP_501_NOT_IMPLEMENTED
                success = False

            elif workflow_status == "blocked":
                message = "The agent request was blocked."
                http_status = status.HTTP_400_BAD_REQUEST
                success = False

            elif workflow_status == "failed":
                message = "The agent workflow failed."
                http_status = status.HTTP_503_SERVICE_UNAVAILABLE
                success = False

        response_data = {
            "request_id": result.get("request_id"),
            "intent": result.get("intent"),
            "plan": plan,
            "executed_agents": list(executed_agents),
            "pending_agents": pending_agents,
            "workflow_status": workflow_status,
            "guardrail_status": result.get("guardrail_status"),
            "final_response": result.get("final_response"),
            "agent_results": agent_results,
            "evidence": result.get("evidence", []),
            **approval_data,
        }

        return global_response_format(
            status_value=success,
            data=response_data,
            status_code=http_status,
            status_message=message,
        )

    except Exception:
        # Do not expose internal exception details.
        return global_response_format(
            status_value=False,
            data=None,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message=(
                "An unexpected error occurred while "
                "processing the agent request."
            ),
        )
