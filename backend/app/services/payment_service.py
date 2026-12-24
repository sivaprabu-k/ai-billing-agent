from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import func
from app.models import Payment, Refund, Invoice
from app.schemas import PaymentCreate
from app.services.notification_service import create_notification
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


def get_invoice_net_paid(
    db: Session,
    invoice_id: int,
) -> Decimal:
    """Calculate net collected amount after successful refunds."""

    total_payments = (
        db.query(
            func.coalesce(
                func.sum(Payment.amount),
                Decimal("0.00"),
            )
        )
        .filter(
            Payment.invoice_id == invoice_id,
            Payment.status == "Successful",
        )
        .scalar()
    )

    total_refunds = (
        db.query(
            func.coalesce(
                func.sum(Refund.amount),
                Decimal("0.00"),
            )
        )
        .join(Payment, Refund.payment_id == Payment.id)
        .filter(
            Payment.invoice_id == invoice_id,
            Payment.status == "Successful",
            Refund.status == "Successful",
        )
        .scalar()
    )

    return max(
        round_money(total_payments - total_refunds),
        Decimal("0.00"),
    )


def record_payment(
    db: Session,
    payment_data: PaymentCreate,
) -> Payment:
    """Record a payment, update invoice status, and notify the customer."""

    try:
        invoice = (
            db.query(Invoice)
            .filter(Invoice.id == payment_data.invoice_id)
            .with_for_update()
            .first()
        )

        if not invoice:
            raise ValueError("Invoice not found")

        if payment_data.amount <= Decimal("0.00"):
            raise ValueError("Payment amount must be greater than zero")

        payment_amount = round_money(payment_data.amount)

        allowed_statuses = (
            "Issued",
            "Overdue",
            "Partially Paid",
        )

        if invoice.status not in allowed_statuses:
            raise ValueError(
                "Payments can only be recorded for "
                "Issued, Overdue, or Partially Paid invoices"
            )

        total_paid = get_invoice_net_paid(
            db=db,
            invoice_id=invoice.id,
        )

        outstanding_balance = max(
            round_money(invoice.total_amount - total_paid),
            Decimal("0.00"),
        )

        if outstanding_balance <= Decimal("0.00"):
            raise ValueError(
                "This invoice has no outstanding balance"
            )

        if payment_amount > outstanding_balance:
            raise ValueError(
                f"Payment amount exceeds the outstanding balance "
                f"of {outstanding_balance}"
            )

        new_payment = Payment(
            invoice_id=invoice.id,
            amount=payment_amount,
            payment_method=payment_data.payment_method,
            payment_reference=payment_data.payment_reference,
            payment_date=payment_data.payment_date,
            status="Successful",
            notes=payment_data.notes,
        )

        db.add(new_payment)
        db.flush()

        updated_total_paid = round_money(
            total_paid + payment_amount
        )

        if updated_total_paid >= invoice.total_amount:
            invoice.status = "Paid"
        else:
            invoice.status = "Partially Paid"

        db.commit()
        db.refresh(new_payment)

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

        if constraint_name == "payments_payment_reference_key":
            raise ValueError(
                "Payment reference already exists"
            ) from exc

        raise RuntimeError(
            "Payment recording failed"
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Payment recording failed") from exc

    try:
        create_notification(
            db=db,
            customer_id=invoice.customer_id,
            payment_id=new_payment.id,
            notification_type="Payment Successful",
            subject=f"Payment received for invoice {invoice.invoice_number}",
            message=(
                f"Hello {invoice.customer.name},\n\n"
                f"We have successfully received your payment.\n\n"
                f"Invoice: {invoice.invoice_number}\n"
                f"Payment Amount: {payment_amount}\n"
                f"Payment Reference: "
                f"{new_payment.payment_reference or 'N/A'}\n"
                f"Invoice Status: {invoice.status}\n\n"
                "Thank you for your payment."
            ),
        )

    except (ValueError, RuntimeError):
        pass

    return new_payment


def get_payment_by_id(
    db: Session,
    payment_id: int,
) -> Payment | None:
    """Retrieve a payment by its ID."""

    try:
        return (
            db.query(Payment)
            .filter(Payment.id == payment_id)
            .first()
        )

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve payment"
        ) from exc


def get_payments(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
    invoice_id: int | None = None,
) -> dict:
    """Retrieve payments with search, filters, and pagination."""

    try:
        allowed_statuses = (
            "Successful",
            "Failed",
            "Pending",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid payment status")

        query = db.query(Payment)

        query = apply_search(
            query=query,
            search=search,
            search_fields=[
                Payment.payment_reference,
                Payment.payment_method,
            ],
        )

        query = apply_filters(
            query=query,
            filters={
                Payment.status: status,
                Payment.invoice_id: invoice_id,
            },
        )

        return paginate_query(
            query=query,
            page=page,
            limit=limit,
            order_by=Payment.id.desc(),
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve payments"
        ) from exc


def get_invoice_payments(
    db: Session,
    invoice_id: int,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
) -> dict:
    """Retrieve paginated payment history for an invoice."""

    try:
        invoice = (
            db.query(Invoice)
            .filter(Invoice.id == invoice_id)
            .first()
        )

        if not invoice:
            raise ValueError("Invoice not found")

        return get_payments(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=status,
            invoice_id=invoice_id,
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve invoice payments"
        ) from exc


def get_invoice_payment_summary(
    db: Session,
    invoice_id: int,
) -> dict:
    """Calculate net collected amount and outstanding balance."""

    try:
        invoice = (
            db.query(Invoice)
            .filter(Invoice.id == invoice_id)
            .first()
        )

        if not invoice:
            raise ValueError("Invoice not found")

        total_paid = get_invoice_net_paid(
            db=db,
            invoice_id=invoice_id,
        )

        outstanding_balance = max(
            round_money(invoice.total_amount - total_paid),
            Decimal("0.00"),
        )

        return {
            "invoice_id": invoice_id,
            "total_paid": total_paid,
            "outstanding_balance": outstanding_balance,
        }

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve invoice payment summary"
        ) from exc


def get_payment_verification_data(
    db: Session,
    payment_id: int | None = None,
    invoice_id: int | None = None,
    customer_id: int | None = None,
) -> dict:
    """
    Retrieve payment verification data using trusted
    database records.

    Supports individual payment and invoice-level verification.
    Enforces customer ownership when customer_id is provided.
    This function is strictly read-only.
    """

    try:
        payment = None

        # Retrieve individual payment when requested.
        if payment_id is not None:
            payment = get_payment_by_id(
                db=db,
                payment_id=payment_id,
            )

            if not payment:
                raise ValueError("Payment record not found")

            # Validate payment and invoice relationship.
            if (
                invoice_id is not None
                and payment.invoice_id != invoice_id
            ):
                raise ValueError(
                    "The payment does not belong to the specified invoice"
                )

            invoice_id = payment.invoice_id

        if invoice_id is None:
            raise ValueError(
                "A valid payment ID or invoice ID is required"
            )

        # Retrieve invoice payment summary.
        summary = get_invoice_payment_summary(
            db=db,
            invoice_id=invoice_id,
        )

        invoice = (
            db.query(Invoice)
            .filter(Invoice.id == invoice_id)
            .first()
        )

        if not invoice:
            raise ValueError("Invoice record not found")

        # Enforce customer ownership.
        if (
            customer_id is not None
            and invoice.customer_id != customer_id
        ):
            raise PermissionError(
                "You are not authorized to access this payment record"
            )

        # Retrieve invoice payment history.
        payment_history = (
            db.query(Payment)
            .filter(Payment.invoice_id == invoice.id)
            .order_by(Payment.id.asc())
            .all()
        )

        verified_payments = (
            [payment]
            if payment is not None
            else payment_history
        )

        return {
            "invoice": invoice,
            "payment": payment,
            "payments": verified_payments,
            "summary": summary,
        }

    except (ValueError, PermissionError):
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve payment verification data"
        ) from exc