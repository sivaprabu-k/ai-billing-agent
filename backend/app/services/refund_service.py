from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import func
from app.models import Payment, Refund, Invoice
from app.schemas import RefundCreate
from app.services.payment_service import get_invoice_net_paid
from app.utils.query_helpers import (
    apply_search,
    apply_filters,
    paginate_query,
)


TWO_DECIMAL_PLACES = Decimal("0.01")


def round_money(amount: Decimal) -> Decimal:
    """Round a monetary amount to two decimal places."""
    return amount.quantize(
        TWO_DECIMAL_PLACES,
        rounding=ROUND_HALF_UP,
    )


def create_refund(
    db: Session,
    refund_data: RefundCreate,
) -> Refund:
    """Create a pending refund for a successful payment."""

    try:
        # Lock the payment to prevent concurrent refund creation.
        payment = (
            db.query(Payment)
            .filter(Payment.id == refund_data.payment_id)
            .with_for_update()
            .first()
        )

        if not payment:
            raise ValueError("Payment not found")

        if payment.status != "Successful":
            raise ValueError(
                "Refunds can only be created for successful payments"
            )

        if refund_data.amount <= Decimal("0.00"):
            raise ValueError(
                "Refund amount must be greater than zero"
            )

        refund_amount = round_money(refund_data.amount)

        reserved_amount = (
            db.query(
                func.coalesce(
                    func.sum(Refund.amount),
                    Decimal("0.00"),
                )
            )
            .filter(
                Refund.payment_id == payment.id,
                Refund.status.in_(("Pending", "Successful")),
            )
            .scalar()
        )

        reserved_amount = round_money(reserved_amount)

        refundable_balance = max(
            round_money(payment.amount - reserved_amount),
            Decimal("0.00"),
        )

        if refundable_balance <= Decimal("0.00"):
            raise ValueError(
                "This payment has no remaining refundable balance"
            )

        if refund_amount > refundable_balance:
            raise ValueError(
                f"Refund amount exceeds the remaining refundable "
                f"balance of {refundable_balance}"
            )

        new_refund = Refund(
            payment_id=payment.id,
            amount=refund_amount,
            refund_reference=refund_data.refund_reference,
            refund_reason=refund_data.refund_reason,
            refund_date=refund_data.refund_date,
            status="Pending",
            notes=refund_data.notes,
        )

        db.add(new_refund)
        db.commit()
        db.refresh(new_refund)

        return new_refund

    except ValueError:
        db.rollback()
        raise

    except IntegrityError as exc:
        db.rollback()

        constraint_name = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None,
        )

        if constraint_name == "refunds_refund_reference_key":
            raise ValueError(
                "Refund reference already exists"
            ) from exc

        raise RuntimeError(
            "Refund creation failed"
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Refund creation failed") from exc


def update_refund_status(
    db: Session,
    refund_id: int,
    new_status: str,
) -> Refund:
    """Update a pending refund and recalculate invoice status."""

    try:
        allowed_statuses = ("Successful", "Failed")

        if new_status not in allowed_statuses:
            raise ValueError("Invalid refund status")

        # Retrieve refund to identify its associated payment.
        refund = (
            db.query(Refund)
            .filter(Refund.id == refund_id)
            .first()
        )

        if not refund:
            raise ValueError("Refund not found")

        # Retrieve payment to identify its associated invoice.
        payment = (
            db.query(Payment)
            .filter(Payment.id == refund.payment_id)
            .first()
        )

        if not payment:
            raise ValueError("Payment not found")

        # Lock invoice first to prevent concurrent financial updates.
        invoice = (
            db.query(Invoice)
            .filter(Invoice.id == payment.invoice_id)
            .with_for_update()
            .first()
        )

        if not invoice:
            raise ValueError("Invoice not found")

        # Lock payment to serialize refund operations.
        payment = (
            db.query(Payment)
            .filter(Payment.id == payment.id)
            .with_for_update()
            .first()
        )

        if not payment:
            raise ValueError("Payment not found")

        # Re-fetch and lock refund before changing its status.
        refund = (
            db.query(Refund)
            .filter(Refund.id == refund_id)
            .with_for_update()
            .first()
        )

        if not refund:
            raise ValueError("Refund not found")

        if refund.status != "Pending":
            raise ValueError(
                "Only pending refunds can be updated"
            )

        refund.status = new_status

        # Only successful refunds affect invoice financial calculations.
        if new_status == "Successful":

            total_paid = get_invoice_net_paid(
                db=db,
                invoice_id=invoice.id,
            )

            if total_paid >= invoice.total_amount:
                invoice.status = "Paid"

            elif total_paid > Decimal("0.00"):
                invoice.status = "Partially Paid"

            else:
                # No net payment remains after the refund.
                if invoice.due_date and invoice.due_date < date.today():
                    invoice.status = "Overdue"
                else:
                    invoice.status = "Issued"

        db.commit()
        db.refresh(refund)

        return refund

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError(
            "Refund status update failed"
        ) from exc


def get_refund_by_id(
    db: Session,
    refund_id: int,
) -> Refund | None:
    """Retrieve a refund by its ID."""

    try:
        return (
            db.query(Refund)
            .filter(Refund.id == refund_id)
            .first()
        )

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve refund"
        ) from exc


def get_refunds(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
    payment_id: int | None = None,
) -> dict:
    """Retrieve refunds with search, filters, and pagination."""

    try:
        allowed_statuses = (
            "Pending",
            "Successful",
            "Failed",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid refund status")

        query = db.query(Refund)

        query = apply_search(
            query=query,
            search=search,
            search_fields=[
                Refund.refund_reference,
                Refund.refund_reason,
            ],
        )

        query = apply_filters(
            query=query,
            filters={
                Refund.status: status,
                Refund.payment_id: payment_id,
            },
        )

        return paginate_query(
            query=query,
            page=page,
            limit=limit,
            order_by=Refund.id.desc(),
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve refunds"
        ) from exc


def get_payment_refunds(
    db: Session,
    payment_id: int,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
) -> dict:
    """Retrieve paginated refund history for a payment."""

    try:
        payment = (
            db.query(Payment)
            .filter(Payment.id == payment_id)
            .first()
        )

        if not payment:
            raise ValueError("Payment not found")

        return get_refunds(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=status,
            payment_id=payment_id,
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve payment refunds"
        ) from exc
