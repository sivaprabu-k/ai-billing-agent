from sqlalchemy.orm import Session
from app.services.notification_service import create_notification
from sqlalchemy.exc import SQLAlchemyError
from app.models import (
    Dispute,
    DisputeHistory,
    Invoice,
    Payment,
)
from app.schemas import DisputeCreate
from app.utils.query_helpers import (
    apply_search,
    apply_filters,
    paginate_query,
)
from datetime import datetime, timezone


def _notify_dispute_customer(
    db: Session,
    dispute: Dispute,
    notification_type: str,
    subject: str,
    message: str,
) -> None:
    """Send a dispute notification without affecting the dispute operation."""

    try:
        invoice = None

        if dispute.invoice_id is not None:
            invoice = (
                db.query(Invoice)
                .filter(Invoice.id == dispute.invoice_id)
                .first()
            )

        elif dispute.payment_id is not None:
            payment = (
                db.query(Payment)
                .filter(Payment.id == dispute.payment_id)
                .first()
            )

            if payment:
                invoice = (
                    db.query(Invoice)
                    .filter(Invoice.id == payment.invoice_id)
                    .first()
                )

        if not invoice:
            return

        create_notification(
            db=db,
            customer_id=invoice.customer_id,
            invoice_id=dispute.invoice_id,
            payment_id=dispute.payment_id,
            dispute_id=dispute.id,
            notification_type=notification_type,
            subject=subject,
            message=message,
        )

    except (ValueError, RuntimeError, SQLAlchemyError):
        db.rollback()


def create_dispute(
    db: Session,
    dispute_data: DisputeCreate,
    created_by: int,
) -> Dispute:
    """Create a dispute and its initial history record."""

    try:
        invoice = None
        payment = None

        if dispute_data.invoice_id is not None:
            invoice = (
                db.query(Invoice)
                .filter(
                    Invoice.id == dispute_data.invoice_id
                )
                .first()
            )

            if not invoice:
                raise ValueError("Invoice not found")

        if dispute_data.payment_id is not None:
            payment = (
                db.query(Payment)
                .filter(
                    Payment.id == dispute_data.payment_id
                )
                .first()
            )

            if not payment:
                raise ValueError("Payment not found")

        if invoice and payment:
            if payment.invoice_id != invoice.id:
                raise ValueError("Payment does not belong to the specified invoice")

        dispute_type = dispute_data.dispute_type.strip()
        description = dispute_data.description.strip()

        if not dispute_type:
            raise ValueError("Dispute type cannot be empty")

        if not description:
            raise ValueError("Dispute description cannot be empty")

        if dispute_data.disputed_amount <= 0:
            raise ValueError("Disputed amount must be greater than zero")

        new_dispute = Dispute(
            invoice_id=dispute_data.invoice_id,
            payment_id=dispute_data.payment_id,
            dispute_type=dispute_type,
            description=description,
            disputed_amount=dispute_data.disputed_amount,
            status="Open",
        )

        db.add(new_dispute)
        db.flush()

        history = DisputeHistory(
            dispute_id=new_dispute.id,
            action="Created",
            previous_status=None,
            new_status="Open",
            changed_by=created_by,
            comment="Dispute created",
        )

        db.add(history)
        db.commit()
        db.refresh(new_dispute)

        _notify_dispute_customer(
            db=db,
            dispute=new_dispute,
            notification_type="Dispute Created",
            subject=f"Dispute #{new_dispute.id} has been created",
            message=(
                f"Your dispute #{new_dispute.id} has been successfully created.\n\n"
                f"Dispute Type: {new_dispute.dispute_type}\n"
                f"Description: {new_dispute.description}\n"
                f"Disputed Amount: {new_dispute.disputed_amount}\n"
                f"Status: {new_dispute.status}\n\n"
                "Our team will review your dispute."
            ),
        )

        return new_dispute

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Dispute creation failed") from exc


def get_disputes(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
    invoice_id: int | None = None,
    payment_id: int | None = None,
) -> dict:
    """Retrieve disputes with search, filters, and pagination."""
    try:
        query = db.query(Dispute)

        query = apply_search(
            query,
            search,
            [
                Dispute.dispute_type,
                Dispute.description,
            ],
        )

        query = apply_filters(
            query,
            {
                Dispute.status: status,
                Dispute.invoice_id: invoice_id,
                Dispute.payment_id: payment_id,
            },
        )

        result = paginate_query(
            query,
            page=page,
            limit=limit,
            order_by=Dispute.created_at.desc(),
        )

        return result

    except ValueError:
        raise
    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve disputes") from exc


def get_dispute_by_id(
    db: Session,
    dispute_id: int,
) -> Dispute:
    """Retrieve a dispute by its ID."""
    try:
        dispute = (
            db.query(Dispute)
            .filter(Dispute.id == dispute_id)
            .first()
        )

        if not dispute:
            raise ValueError("Dispute not found")

        return dispute

    except ValueError:
        raise
    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve dispute") from exc



def update_dispute_status(
    db: Session,
    dispute_id: int,
    new_status: str,
    changed_by: int,
    comment: str | None = None,
) -> Dispute:
    """Update dispute status and create a history record."""

    try:
        dispute = (
            db.query(Dispute)
            .filter(Dispute.id == dispute_id)
            .with_for_update()
            .first()
        )

        if not dispute:
            raise ValueError("Dispute not found")

        if dispute.status != "Open" or new_status != "Under Review":
            raise ValueError(
                f"Cannot change dispute status from "
                f"{dispute.status} to {new_status}"
            )

        if comment is not None:
            comment = comment.strip()

            if not comment:
                raise ValueError("Comment cannot be empty")

        previous_status = dispute.status
        dispute.status = new_status

        history = DisputeHistory(
            dispute_id=dispute.id,
            action="Status Updated",
            previous_status=previous_status,
            new_status=new_status,
            changed_by=changed_by,
            comment=comment,
        )

        db.add(history)

        db.commit()
        db.refresh(dispute)

        _notify_dispute_customer(
            db=db,
            dispute=dispute,
            notification_type="Dispute Status Updated",
            subject=f"Dispute #{dispute.id} is under review",
            message=(
                f"Your dispute #{dispute.id} is now under review.\n\n"
                f"Dispute Type: {dispute.dispute_type}\n"
                f"Status: {dispute.status}\n"
                f"Comment: {comment or 'No additional comments'}\n\n"
                "We will notify you when a decision has been made."
            ),
        )

        return dispute

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to update dispute status") from exc



def resolve_dispute(
    db: Session,
    dispute_id: int,
    resolution: str,
    resolved_by: int,
) -> Dispute:
    """Resolve a dispute and create a history record."""

    try:
        dispute = (
            db.query(Dispute)
            .filter(Dispute.id == dispute_id)
            .with_for_update()
            .first()
        )

        if not dispute:
            raise ValueError("Dispute not found")

        if dispute.status != "Under Review":
            raise ValueError("Only disputes under review can be resolved")

        resolution = resolution.strip()

        if not resolution:
            raise ValueError("Resolution details cannot be empty")

        previous_status = dispute.status

        dispute.status = "Resolved"
        dispute.resolution = resolution
        dispute.resolved_by = resolved_by
        dispute.resolved_at = datetime.now(timezone.utc)

        history = DisputeHistory(
            dispute_id=dispute.id,
            action="Resolved",
            previous_status=previous_status,
            new_status="Resolved",
            changed_by=resolved_by,
            comment=resolution,
        )

        db.add(history)
        db.commit()
        db.refresh(dispute)

        _notify_dispute_customer(
            db=db,
            dispute=dispute,
            notification_type="Dispute Resolved",
            subject=f"Dispute #{dispute.id} has been resolved",
            message=(
                f"Your dispute #{dispute.id} has been resolved.\n\n"
                f"Dispute Type: {dispute.dispute_type}\n"
                f"Status: {dispute.status}\n"
                f"Resolution: {dispute.resolution}\n\n"
                "Thank you."
            ),
        )

        return dispute

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to resolve dispute") from exc


def reject_dispute(
    db: Session,
    dispute_id: int,
    reason: str,
    rejected_by: int,
) -> Dispute:
    """Reject a dispute and notify its customer."""

    try:
        dispute = (
            db.query(Dispute)
            .filter(Dispute.id == dispute_id)
            .with_for_update()
            .first()
        )

        if not dispute:
            raise ValueError("Dispute not found")

        if dispute.status != "Under Review":
            raise ValueError("Only disputes under review can be rejected")

        reason = reason.strip()

        if not reason:
            raise ValueError("Rejection reason cannot be empty")

        previous_status = dispute.status
        dispute.status = "Rejected"

        history = DisputeHistory(
            dispute_id=dispute.id,
            action="Rejected",
            previous_status=previous_status,
            new_status="Rejected",
            changed_by=rejected_by,
            comment=reason,
        )

        db.add(history)
        db.commit()
        db.refresh(dispute)

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to reject dispute") from exc

    _notify_dispute_customer(
        db=db,
        dispute=dispute,
        notification_type="Dispute Rejected",
        subject=f"Dispute #{dispute.id} has been rejected",
        message=(
            f"Your dispute #{dispute.id} has been rejected.\n\n"
            f"Dispute Type: {dispute.dispute_type}\n"
            f"Status: {dispute.status}\n"
            f"Rejection Reason: {reason}\n\n"
            "Thank you."
        ),
    )

    return dispute


def add_dispute_comment(
    db: Session,
    dispute_id: int,
    comment: str,
    created_by: int,
) -> DisputeHistory:
    """Add a comment to a dispute and create a history record."""

    try:
        dispute = (
            db.query(Dispute)
            .filter(Dispute.id == dispute_id)
            .first()
        )

        if not dispute:
            raise ValueError("Dispute not found")

        comment = comment.strip()

        if not comment:
            raise ValueError("Comment cannot be empty")

        history = DisputeHistory(
            dispute_id=dispute.id,
            action="Comment Added",
            previous_status=None,
            new_status=None,
            changed_by=created_by,
            comment=comment,
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return history

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to add dispute comment") from exc


def get_dispute_history(
    db: Session,
    dispute_id: int,
    page: int = 1,
    limit: int = 10,
) -> dict:
    """Retrieve dispute history with pagination."""

    try:
        dispute = (
            db.query(Dispute)
            .filter(Dispute.id == dispute_id)
            .first()
        )

        if not dispute:
            raise ValueError("Dispute not found")

        query = (
            db.query(DisputeHistory)
            .filter(
                DisputeHistory.dispute_id == dispute_id
            )
        )

        result = paginate_query(
            query,
            page=page,
            limit=limit,
            order_by=DisputeHistory.created_at.desc(),
        )

        return result

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve dispute history") from exc
