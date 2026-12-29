from decimal import Decimal
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.models import Invoice, Payment, Refund
from app.services.payment_service import (
    get_invoice_net_paid,
    round_money,
)


def _build_status_breakdown(records) -> dict:
    """Build count and amount totals grouped by record status."""

    breakdown = {}

    for record in records:
        status = record.status

        if status not in breakdown:
            breakdown[status] = {
                "count": 0,
                "amount": Decimal("0.00"),
            }

        breakdown[status]["count"] += 1
        breakdown[status]["amount"] += record.amount

    for status_data in breakdown.values():
        status_data["amount"] = round_money(
            status_data["amount"]
        )

    return breakdown


def get_billing_analysis_data(
    db: Session,
    invoice_id: int,
    customer_id: int | None = None,
) -> dict:
    """
    Retrieve complete invoice, payment, and refund information.

    This service is strictly read-only.
    """

    try:
        invoice = (
            db.query(Invoice)
            .filter(Invoice.id == invoice_id)
            .first()
        )

        if not invoice:
            raise ValueError("Invoice not found")

        if (
            customer_id is not None
            and invoice.customer_id != customer_id
        ):
            raise PermissionError(
                "You are not authorized to access this invoice."
            )

        payments = (
            db.query(Payment)
            .filter(Payment.invoice_id == invoice.id)
            .order_by(Payment.id.asc())
            .all()
        )

        refunds = (
            db.query(Refund)
            .join(Payment, Refund.payment_id == Payment.id)
            .filter(Payment.invoice_id == invoice.id)
            .order_by(Refund.id.asc())
            .all()
        )

        payment_breakdown = _build_status_breakdown(
            payments
        )

        refund_breakdown = _build_status_breakdown(
            refunds
        )

        gross_successful_payments = sum(
            (
                payment.amount
                for payment in payments
                if payment.status == "Successful"
            ),
            Decimal("0.00"),
        )

        successful_refunds = sum(
            (
                refund.amount
                for refund in refunds
                if refund.status == "Successful"
            ),
            Decimal("0.00"),
        )

        pending_refunds = sum(
            (
                refund.amount
                for refund in refunds
                if refund.status == "Pending"
            ),
            Decimal("0.00"),
        )

        net_paid = get_invoice_net_paid(
            db=db,
            invoice_id=invoice.id,
        )

        outstanding_balance = max(
            round_money(invoice.total_amount - net_paid),
            Decimal("0.00"),
        )

        return {
            "invoice": invoice,
            "payments": payments,
            "refunds": refunds,
            "payment_breakdown": payment_breakdown,
            "refund_breakdown": refund_breakdown,
            "summary": {
                "invoice_total": round_money(
                    invoice.total_amount
                ),
                "gross_successful_payments": round_money(
                    gross_successful_payments
                ),
                "successful_refunds": round_money(
                    successful_refunds
                ),
                "pending_refunds": round_money(
                    pending_refunds
                ),
                "net_paid": net_paid,
                "outstanding_balance": outstanding_balance,
            },
        }

    except (ValueError, PermissionError):
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Billing analysis data retrieval failed"
        ) from exc
