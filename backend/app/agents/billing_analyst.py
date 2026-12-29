from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.agents.state import AgentResult, AgentState, Evidence
from app.services.billing_analysis_service import (
    get_billing_analysis_data,
)


AGENT_NAME = "billing_analyst"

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
    """Build a consistent Billing Analyst failure response."""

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
                "error_type": "billing_analysis_error",
                "message": message,
                "retryable": retryable,
            }
        ],
        "final_response": message,
        "workflow_status": workflow_status,
        "current_agent": AGENT_NAME,
    }


def _serialize_breakdown(breakdown: dict) -> dict:
    """Convert monetary breakdown values into JSON-safe strings."""

    return {
        status: {
            "count": values["count"],
            "amount": str(values["amount"]),
        }
        for status, values in breakdown.items()
    }


def billing_analyst_node(
    state: AgentState,
    db: Session,
) -> dict:
    """
    Analyze invoice, payment, and refund information.

    This agent is strictly read-only and uses deterministic
    financial calculations from the billing analysis service.
    """

    principal_type = state.get("principal_type")
    user_role = state.get("user_role")
    customer_id = state.get("customer_id")
    invoice_id = state.get("invoice_id")

    # Validate the authenticated principal.
    if not _validate_agent_access(
        principal_type=principal_type,
        user_role=user_role,
        customer_id=customer_id,
    ):
        return _build_failure_result(
            message="You are not authorized to access billing analysis.",
            workflow_status="blocked",
        )

    # Billing analysis requires an invoice identifier.
    if invoice_id is None:
        return _build_failure_result(
            message="A valid invoice ID is required for billing analysis.",
            workflow_status="blocked",
        )

    try:
        analysis_data = get_billing_analysis_data(
            db=db,
            invoice_id=invoice_id,
            customer_id=(
                customer_id
                if principal_type == "customer"
                else None
            ),
        )

        invoice = analysis_data["invoice"]
        payments = analysis_data["payments"]
        refunds = analysis_data["refunds"]
        summary = analysis_data["summary"]

        payment_breakdown = analysis_data["payment_breakdown"]
        refund_breakdown = analysis_data["refund_breakdown"]

        # Build payment findings.
        payment_findings = []

        for payment in payments:
            payment_findings.append({
                "payment_id": payment.id,
                "amount": str(payment.amount),
                "status": payment.status,
                "payment_method": payment.payment_method,
                "payment_reference": payment.payment_reference,
                "payment_date": payment.payment_date.isoformat(),
            })

        # Build refund findings.
        refund_findings = []

        for refund in refunds:
            refund_findings.append({
                "refund_id": refund.id,
                "payment_id": refund.payment_id,
                "amount": str(refund.amount),
                "status": refund.status,
                "refund_reference": refund.refund_reference,
                "refund_reason": refund.refund_reason,
                "refund_date": refund.refund_date.isoformat(),
            })

        # Build trusted invoice, payment, and refund evidence.
        evidence: list[Evidence] = [
            {
                "source": "invoice",
                "source_id": invoice.id,
                "content": (
                    f"Invoice {invoice.invoice_number}: "
                    f"customer ID {invoice.customer_id}, "
                    f"invoice total {summary['invoice_total']}, "
                    f"invoice status {invoice.status}."
                ),
                "relevance_score": 1.0,
            }
        ]

        for payment in payments:
            evidence.append({
                "source": "payment",
                "source_id": payment.id,
                "content": (
                    f"Payment ID {payment.id}, "
                    f"invoice ID {invoice.id}, "
                    f"amount {payment.amount}, "
                    f"status {payment.status}, "
                    f"reference {payment.payment_reference or 'N/A'}."
                ),
                "relevance_score": 1.0,
            })

        for refund in refunds:
            evidence.append({
                "source": "refund",
                "source_id": refund.id,
                "content": (
                    f"Refund ID {refund.id}, "
                    f"payment ID {refund.payment_id}, "
                    f"amount {refund.amount}, "
                    f"status {refund.status}, "
                    f"reference {refund.refund_reference or 'N/A'}."
                ),
                "relevance_score": 1.0,
            })

        # Generate deterministic billing findings.
        final_response = (
            f"Billing analysis completed for invoice "
            f"{invoice.invoice_number}. "
            f"Invoice total: {summary['invoice_total']}. "
            f"Gross successful payments: "
            f"{summary['gross_successful_payments']}. "
            f"Successful refunds: {summary['successful_refunds']}. "
            f"Pending refunds: {summary['pending_refunds']}. "
            f"Net amount paid: {summary['net_paid']}. "
            f"Outstanding balance: "
            f"{summary['outstanding_balance']}."
        )

        result: AgentResult = {
            "agent": AGENT_NAME,
            "status": "completed",
            "summary": final_response,
            "data": {
                "invoice_id": invoice.id,
                "invoice_number": invoice.invoice_number,
                "invoice_status": invoice.status,
                "summary": {
                    key: str(value)
                    for key, value in summary.items()
                },
                "payment_breakdown": _serialize_breakdown(
                    payment_breakdown
                ),
                "refund_breakdown": _serialize_breakdown(
                    refund_breakdown
                ),
                "payments": payment_findings,
                "refunds": refund_findings,
            },
        }

        return {
            "agent_results": [result],
            "evidence": evidence,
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
        return _build_failure_result(
            message=str(exc),
        )

    except (SQLAlchemyError, RuntimeError):
        return _build_failure_result(
            message=(
                "A database error occurred during billing analysis."
            ),
            retryable=True,
        )
