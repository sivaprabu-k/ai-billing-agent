from sqlalchemy.orm import Session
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
    """Reject a dispute and create a history record."""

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

        return dispute

    except ValueError:
        db.rollback()
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to reject dispute") from exc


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
            .with_for_update()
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
