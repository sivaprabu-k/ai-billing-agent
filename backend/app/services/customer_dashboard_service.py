from decimal import Decimal
from sqlalchemy import func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.models import (
    Invoice,
    Payment,
    Dispute,
)

def get_customer_dashboard(
    db: Session,
    customer_id: int,
) -> dict:

    try:
        invoices = (
            db.query(Invoice)
            .filter(Invoice.customer_id == customer_id)
            .order_by(Invoice.id.desc())
            .all()
        )

        total_invoices = len(invoices)

        paid_invoices = sum(
            1 for invoice in invoices
            if invoice.status == "Paid"
        )

        pending_invoices = sum(
            1 for invoice in invoices
            if invoice.status in (
                "Issued",
                "Partially Paid",
                "Overdue",
            )
        )

        total_amount_paid = (
            db.query(
                func.coalesce(func.sum(Payment.amount), 0)
            )
            .join(Invoice, Payment.invoice_id == Invoice.id)
            .filter(
                Invoice.customer_id == customer_id,
                Payment.status == "Successful",
            )
            .scalar()
        ) or Decimal("0.00")

        payments_by_invoice = (
            db.query(
                Payment.invoice_id,
                func.sum(Payment.amount).label("total_paid"),
            )
            .join(Invoice, Payment.invoice_id == Invoice.id)
            .filter(
                Invoice.customer_id == customer_id,
                Payment.status == "Successful",
            )
            .group_by(Payment.invoice_id)
            .all()
        )

        paid_amounts = {
            invoice_id: total_paid
            for invoice_id, total_paid in payments_by_invoice
        }

        outstanding_balance = sum(
            (
                max(
                    invoice.total_amount
                    - paid_amounts.get(invoice.id, Decimal("0.00")),
                    Decimal("0.00"),
                )
                for invoice in invoices
                if invoice.status in (
                    "Issued",
                    "Partially Paid",
                    "Overdue",
                )
            ),
            Decimal("0.00"),
        )

        customer_invoice_ids = [
            invoice.id for invoice in invoices
        ]

        customer_payment_ids = (
            db.query(Payment.id)
            .join(Invoice, Payment.invoice_id == Invoice.id)
            .filter(Invoice.customer_id == customer_id)
            .subquery()
        )

        total_disputes = (
            db.query(
                func.count(func.distinct(Dispute.id))
            )
            .filter(
                or_(
                    Dispute.invoice_id.in_(customer_invoice_ids),
                    Dispute.payment_id.in_(customer_payment_ids),
                )
            )
            .scalar()
        ) or 0

        recent_invoices = (
            db.query(Invoice)
            .filter(Invoice.customer_id == customer_id)
            .order_by(
                Invoice.invoice_date.desc(),
                Invoice.id.desc(),
            )
            .limit(5)
            .all()
        )

        recent_invoice_data = [
            {
                "invoice_number": invoice.invoice_number,
                "invoice_date": invoice.invoice_date,
                "due_date": invoice.due_date,
                "total_amount": invoice.total_amount,
                "status": invoice.status,
            }
            for invoice in recent_invoices
        ]

        recent_payments = (
            db.query(Payment, Invoice.invoice_number)
            .join(Invoice, Payment.invoice_id == Invoice.id)
            .filter(Invoice.customer_id == customer_id)
            .order_by(Payment.payment_date.desc())
            .limit(5)
            .all()
        )

        recent_payment_data = [
            {
                "invoice_number": invoice_number,
                "amount": payment.amount,
                "payment_method": payment.payment_method,
                "payment_date": payment.payment_date,
                "status": payment.status,
            }
            for payment, invoice_number in recent_payments
        ]

        return {
            "summary": {
                "total_invoices": total_invoices,
                "paid_invoices": paid_invoices,
                "pending_invoices": pending_invoices,
                "total_amount_paid": total_amount_paid,
                "outstanding_balance": outstanding_balance,
                "total_disputes": total_disputes,
            },
            "recent_invoices": recent_invoice_data,
            "recent_payments": recent_payment_data,
        }

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to retrieve customer dashboard") from exc