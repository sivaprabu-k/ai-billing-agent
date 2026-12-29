from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.agents.state import AgentResult, AgentState, Evidence
from app.services.payment_service import (
    get_payment_verification_data,
)


AGENT_NAME = "payment_verification"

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
                "error_type": "payment_verification_error",
                "message": message,
                "retryable": retryable,
            }
        ],
        "final_response": message,
        "workflow_status": workflow_status,
    }


def payment_verification_node(
    state: AgentState,
    db: Session,
) -> dict:
    """
    Verify payment and invoice information using
    the existing payment service.

    This agent is strictly read-only.
    """

    principal_type = state.get("principal_type")
    user_role = state.get("user_role")
    customer_id = state.get("customer_id")
    payment_id = state.get("payment_id")
    invoice_id = state.get("invoice_id")

    # Validate authenticated identity.
    if not _validate_agent_access(
        principal_type=principal_type,
        user_role=user_role,
        customer_id=customer_id,
    ):
        return _build_failure_result(
            message="You are not authorized to access payment verification.",
            workflow_status="blocked",
        )

    # Require at least one billing identifier.
    if payment_id is None and invoice_id is None:
        return _build_failure_result(
            message="A valid payment ID or invoice ID is required.",
            workflow_status="blocked",
        )

    try:
        # Delegate database operations and business validation
        # to the existing payment service.
        verification_data = get_payment_verification_data(
            db=db,
            payment_id=payment_id,
            invoice_id=invoice_id,
            customer_id=(
                customer_id
                if principal_type == "customer"
                else None
            ),
        )

        invoice = verification_data["invoice"]
        payment = verification_data["payment"]
        verified_payments = verification_data["payments"]
        summary = verification_data["summary"]

        total_paid = summary["total_paid"]
        outstanding_balance = summary["outstanding_balance"]

        # Build payment findings.
        payment_findings = []

        for record in verified_payments:
            payment_findings.append({
                "payment_id": record.id,
                "invoice_id": record.invoice_id,
                "amount": str(record.amount),
                "status": record.status,
                "payment_method": record.payment_method,
                "payment_reference": record.payment_reference,
                "payment_date": record.payment_date.isoformat(),
            })

        # Build invoice and payment evidence.
        evidence: list[Evidence] = [
            {
                "source": "invoice",
                "source_id": invoice.id,
                "content": (
                    f"Invoice {invoice.invoice_number}: "
                    f"total amount {invoice.total_amount}, "
                    f"status {invoice.status}, "
                    f"customer ID {invoice.customer_id}."
                ),
                "relevance_score": 1.0,
            }
        ]

        for record in verified_payments:
            evidence.append({
                "source": "payment",
                "source_id": record.id,
                "content": (
                    f"Payment ID {record.id}, "
                    f"invoice ID {record.invoice_id}, "
                    f"amount {record.amount}, "
                    f"status {record.status}, "
                    f"reference {record.payment_reference or 'N/A'}."
                ),
                "relevance_score": 1.0,
            })

        # Generate deterministic payment summary.
        if payment is not None:
            if payment.status == "Successful":
                payment_message = "The payment was successful."
            elif payment.status == "Pending":
                payment_message = "The payment is currently pending."
            elif payment.status == "Failed":
                payment_message = "The payment failed."
            else:
                payment_message = (
                    f"The payment has an unrecognized status: "
                    f"{payment.status}."
                )
        else:
            payment_message = (
                f"Retrieved {len(verified_payments)} payment record(s) "
                f"for the invoice."
            )

        final_response = (
            f"{payment_message} "
            f"Invoice: {invoice.invoice_number}. "
            f"Invoice total: {invoice.total_amount}. "
            f"Net amount paid: {total_paid}. "
            f"Outstanding balance: {outstanding_balance}."
        )

        result: AgentResult = {
            "agent": AGENT_NAME,
            "status": "completed",
            "summary": final_response,
            "data": {
                "invoice_id": invoice.id,
                "invoice_number": invoice.invoice_number,
                "invoice_total": str(invoice.total_amount),
                "invoice_status": invoice.status,
                "total_paid": str(total_paid),
                "outstanding_balance": str(outstanding_balance),
                "payments": payment_findings,
            },
        }

        return {
            "agent_results": [result],
            "evidence": evidence,
            "invoice_id": invoice.id,
            "final_response": final_response,
            "workflow_status": "completed",
            "current_agent": AGENT_NAME,
        }

    except PermissionError as exc:
        return _build_failure_result(
            message=str(exc),
            workflow_status="blocked",
        )

    except ValueError as exc:
        message = str(exc)

        # A payment/invoice mismatch is a blocked request.
        if "does not belong" in message.lower():
            return _build_failure_result(
                message=message,
                workflow_status="blocked",
            )

        return _build_failure_result(
            message=message,
            workflow_status="failed",
        )

    except (SQLAlchemyError, RuntimeError):
        return _build_failure_result(
            message="A database error occurred during payment verification.",
            retryable=True,
        )
