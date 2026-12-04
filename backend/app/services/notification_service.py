from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models import (
    Notification,
    Customer,
    Invoice,
    Payment,
    Dispute,
)
from app.services.email_service import send_email
from app.utils.query_helpers import (
    apply_search,
    apply_filters,
    paginate_query,
)


def _deliver_notification(
    db: Session,
    notification: Notification,
) -> Notification:
    """Attempt email delivery and update notification status."""

    try:
        notification.channel = "Email"
        notification.last_attempt_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(notification)

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to prepare notification delivery") from exc

    try:
        send_email(
            recipient=notification.recipient,
            subject=notification.subject,
            message=notification.message,
        )

        notification.status = "Sent"
        notification.sent_at = datetime.now(timezone.utc)
        notification.error_message = None

    except RuntimeError as exc:
        notification.status = "Failed"
        notification.error_message = str(exc)

    try:
        db.commit()
        db.refresh(notification)

        return notification

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to update notification status") from exc



def _validate_invoice_customer(
    db: Session,
    invoice_id: int,
    customer_id: int,
) -> Invoice:
    """Validate that an invoice belongs to the specified customer."""

    invoice = (
        db.query(Invoice)
        .filter(Invoice.id == invoice_id)
        .first()
    )

    if not invoice:
        raise ValueError("Invoice not found")

    if invoice.customer_id != customer_id:
        raise ValueError("Invoice does not belong to this customer")

    return invoice


def _validate_payment_customer(
    db: Session,
    payment_id: int,
    customer_id: int,
    invoice_id: int | None = None,
) -> Payment:
    """Validate payment ownership through its associated invoice."""

    payment = (
        db.query(Payment)
        .filter(Payment.id == payment_id)
        .first()
    )

    if not payment:
        raise ValueError("Payment not found")

    if invoice_id is not None and payment.invoice_id != invoice_id:
        raise ValueError("Payment does not belong to the specified invoice")

    invoice = (
        db.query(Invoice)
        .filter(Invoice.id == payment.invoice_id)
        .first()
    )

    if not invoice:
        raise ValueError("Payment's associated invoice not found")

    if invoice.customer_id != customer_id:
        raise ValueError("Payment does not belong to this customer")

    return payment


def _validate_dispute_customer(
    db: Session,
    dispute_id: int,
    customer_id: int,
) -> Dispute:
    """Validate dispute ownership through its invoice or payment."""

    dispute = (
        db.query(Dispute)
        .filter(Dispute.id == dispute_id)
        .first()
    )

    if not dispute:
        raise ValueError("Dispute not found")

    if dispute.invoice_id is not None:
        invoice = _validate_invoice_customer(
            db=db,
            invoice_id=dispute.invoice_id,
            customer_id=customer_id,
        )

        if dispute.payment_id is not None:
            _validate_payment_customer(
                db=db,
                payment_id=dispute.payment_id,
                customer_id=customer_id,
                invoice_id=invoice.id,
            )

    elif dispute.payment_id is not None:
        _validate_payment_customer(
            db=db,
            payment_id=dispute.payment_id,
            customer_id=customer_id,
        )

    else:
        raise ValueError("Dispute has no associated invoice or payment")

    return dispute


def create_notification(
    db: Session,
    customer_id: int,
    notification_type: str,
    subject: str,
    message: str,
    invoice_id: int | None = None,
    payment_id: int | None = None,
    dispute_id: int | None = None,
) -> Notification:
    """Create a notification record and attempt email delivery."""

    try:
        customer = (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .first()
        )

        if not customer:
            raise ValueError("Customer not found")

        if not customer.email:
            raise ValueError("Customer email address is not available")

        if invoice_id is not None:
            _validate_invoice_customer(
                db=db,
                invoice_id=invoice_id,
                customer_id=customer.id,
            )

        if payment_id is not None:
            _validate_payment_customer(
                db=db,
                payment_id=payment_id,
                customer_id=customer.id,
                invoice_id=invoice_id,
            )

        if dispute_id is not None:
            _validate_dispute_customer(
                db=db,
                dispute_id=dispute_id,
                customer_id=customer.id,
            )

        if not notification_type.strip():
            raise ValueError("Notification type cannot be empty")

        if not subject.strip():
            raise ValueError("Notification subject cannot be empty")

        if not message.strip():
            raise ValueError("Notification message cannot be empty")

        notification = Notification(
            customer_id=customer.id,
            invoice_id=invoice_id,
            payment_id=payment_id,
            dispute_id=dispute_id,
            notification_type=notification_type.strip(),
            channel="Email",
            recipient=customer.email,
            subject=subject.strip(),
            message=message.strip(),
            status="Pending",
            retry_count=0,
        )

        db.add(notification)
        db.commit()
        db.refresh(notification)

        return _deliver_notification(
            db=db,
            notification=notification,
        )

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to create notification") from exc


def retry_notification(
    db: Session,
    notification_id: int,
    max_retries: int = 3,
) -> Notification:
    """Retry a failed email notification."""

    try:
        notification = (
            db.query(Notification)
            .filter(
                Notification.id == notification_id
            )
            .with_for_update()
            .first()
        )

        if not notification:
            raise ValueError("Notification not found")

        if notification.status != "Failed":
            raise ValueError("Only failed notifications can be retried")

        if notification.retry_count >= max_retries:
            raise ValueError("Maximum notification retries exceeded")

        notification.retry_count += 1
        notification.status = "Pending"
        notification.error_message = None
        notification.sent_at = None

        db.commit()
        db.refresh(notification)

        return _deliver_notification(
            db=db,
            notification=notification,
        )

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to retry notification") from exc



def get_notifications(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
    notification_type: str | None = None,
) -> dict:
    """Retrieve notifications with search, filters, and pagination."""

    try:
        query = db.query(Notification)

        query = apply_search(
            query,
            search,
            [
                Notification.notification_type,
                Notification.recipient,
                Notification.subject,
                Notification.message,
            ],
        )

        query = apply_filters(
            query,
            {
                Notification.status: status,
                Notification.notification_type: notification_type,
            },
        )

        result = paginate_query(
            query,
            page=page,
            limit=limit,
            order_by=Notification.created_at.desc(),
        )

        return result

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve notifications"
        ) from exc


def get_notification_by_id(
    db: Session,
    notification_id: int,
) -> Notification:
    """Retrieve a notification by its ID."""

    try:
        notification = (
            db.query(Notification)
            .filter(Notification.id == notification_id)
            .first()
        )

        if not notification:
            raise ValueError("Notification not found")

        return notification

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve notification"
        ) from exc
