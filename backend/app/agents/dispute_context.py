from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.agents.state import AgentResult, AgentState, Evidence
from app.services.dispute_service import get_dispute_by_id
from app.services.customer_dispute_service import (
    get_customer_dispute_by_id,
)


AGENT_NAME = "dispute_context"

STAFF_ROLES = {
    "Admin",
    "Billing Staff",
    "Support Staff",
}


def _validate_agent_access(
    principal_type: str | None,
    user_role: str | None,
    customer_id: int | None,
) -> bool:
    """Validate the authenticated principal."""

    if principal_type == "staff":
        return user_role in STAFF_ROLES

    if principal_type == "customer":
        return customer_id is not None

    return False


def _build_failure_result(
    message: str,
    workflow_status: str = "failed",
    retryable: bool = False,
) -> dict:
    """Build a consistent failure response."""

    result: AgentResult = {
        "agent": AGENT_NAME,
        "status": "failed",
        "summary": message,
        "data": {},
    }

    return {
        "agent_results": [result],
        "errors": [
            {
                "agent": AGENT_NAME,
                "error_type": "dispute_context_error",
                "message": message,
                "retryable": retryable,
            }
        ],
        "final_response": message,
        "workflow_status": workflow_status,
        "current_agent": AGENT_NAME,
    }


def dispute_context_node(
    state: AgentState,
    db: Session,
) -> dict:
    """
    Retrieve and authorize dispute context.

    This node is strictly read-only.
    """

    principal_type = state.get("principal_type")
    user_role = state.get("user_role")
    customer_id = state.get("customer_id")
    dispute_id = state.get("dispute_id")

    if not _validate_agent_access(
        principal_type=principal_type,
        user_role=user_role,
        customer_id=customer_id,
    ):
        return _build_failure_result(
            message="You are not authorized to access dispute information.",
            workflow_status="blocked",
        )

    if dispute_id is None:
        return _build_failure_result(
            message="A valid dispute ID is required.",
            workflow_status="blocked",
        )

    try:
        # Retrieve the dispute using the appropriate
        # staff or customer ownership validation path.
        if principal_type == "customer":
            dispute = get_customer_dispute_by_id(
                db=db,
                customer_id=customer_id,
                dispute_id=dispute_id,
            )
        else:
            dispute = get_dispute_by_id(
                db=db,
                dispute_id=dispute_id,
            )

        if dispute is None:
            return _build_failure_result(
                message="Dispute not found or access denied.",
                workflow_status="blocked",
            )

        invoice = dispute.invoice

        payment = dispute.payment

        # A payment-only dispute can still have an
        # associated invoice through its payment.
        if invoice is None and payment is not None:
            invoice = payment.invoice

        # Validate the relationship independently.
        if (
            dispute.invoice_id is not None
            and payment is not None
            and payment.invoice_id != dispute.invoice_id
        ):
            return _build_failure_result(
                message=(
                    "The dispute contains inconsistent "
                    "invoice and payment references."
                ),
                workflow_status="blocked",
            )

        evidence: list[Evidence] = []

        evidence.append({
            "source": "dispute",
            "source_id": dispute.id,
            "content": (
                f"Dispute ID: {dispute.id}. "
                f"Type: {dispute.dispute_type}. "
                f"Description: {dispute.description}. "
                f"Disputed amount: {dispute.disputed_amount}. "
                f"Status: {dispute.status}."
            ),
            "relevance_score": 1.0,
        })

        if invoice is not None:
            evidence.append({
                "source": "invoice",
                "source_id": invoice.id,
                "content": (
                    f"Invoice ID: {invoice.id}. "
                    f"Invoice number: {invoice.invoice_number}. "
                    f"Total amount: {invoice.total_amount}. "
                    f"Status: {invoice.status}. "
                    f"Customer ID: {invoice.customer_id}."
                ),
                "relevance_score": 1.0,
            })

        if payment is not None:
            evidence.append({
                "source": "payment",
                "source_id": payment.id,
                "content": (
                    f"Payment ID: {payment.id}. "
                    f"Invoice ID: {payment.invoice_id}. "
                    f"Amount: {payment.amount}. "
                    f"Status: {payment.status}. "
                    f"Payment reference: "
                    f"{payment.payment_reference or 'N/A'}."
                ),
                "relevance_score": 1.0,
            })

        # Retrieve complete dispute history.
        history_records = sorted(
            dispute.history,
            key=lambda item: (
                item.created_at,
                item.id,
            ),
        )

        history_findings = []

        for record in history_records:
            history_content = (
                f"Action: {record.action}. "
                f"Previous status: "
                f"{record.previous_status or 'N/A'}. "
                f"New status: {record.new_status or 'N/A'}. "
                f"Comment: {record.comment or 'No comment'}."
            )

            history_findings.append({
                "history_id": record.id,
                "action": record.action,
                "previous_status": record.previous_status,
                "new_status": record.new_status,
                "comment": record.comment,
            })

            evidence.append({
                "source": "dispute_history",
                "source_id": record.id,
                "content": history_content,
                "relevance_score": 1.0,
            })

        result: AgentResult = {
            "agent": AGENT_NAME,
            "status": "completed",
            "summary": (
                f"Dispute {dispute.id} retrieved and "
                f"authorized successfully."
            ),
            "data": {
                "dispute_id": dispute.id,
                "dispute_type": dispute.dispute_type,
                "description": dispute.description,
                "disputed_amount": str(dispute.disputed_amount),
                "dispute_status": dispute.status,
                "invoice_id": (
                    invoice.id if invoice is not None else None
                ),
                "payment_id": (
                    payment.id if payment is not None else None
                ),
                "history": history_findings,
            },
        }

        return {
            "agent_results": [result],
            "evidence": evidence,
            "dispute_id": dispute.id,
            "invoice_id": (
                invoice.id if invoice is not None else None
            ),
            "payment_id": (
                payment.id if payment is not None else None
            ),
            "final_response": result["summary"],
            "workflow_status": "completed",
            "current_agent": AGENT_NAME,
        }

    except PermissionError:
        return _build_failure_result(
            message="You are not authorized to access this dispute.",
            workflow_status="blocked",
        )

    except ValueError as exc:
        return _build_failure_result(
            message=str(exc),
            workflow_status="failed",
        )

    except (SQLAlchemyError, RuntimeError):
        return _build_failure_result(
            message="A database error occurred during dispute retrieval.",
            retryable=True,
        )
