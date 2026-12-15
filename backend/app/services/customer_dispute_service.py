from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from app.models import Dispute, Invoice, Payment
from app.utils.query_helpers import (
    apply_filters,
    paginate_query,
)


def get_customer_disputes(
    db: Session,
    customer_id: int,
    page: int = 1,
    limit: int = 10,
    status: str | None = None,
) -> dict:
    try:
        allowed_statuses = (
            "Open",
            "Under Review",
            "Resolved",
            "Rejected",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid dispute status")

        query = (
            db.query(Dispute)
            .options(
                joinedload(Dispute.invoice).joinedload(
                    Invoice.customer
                ),
                joinedload(Dispute.payment)
                .joinedload(Payment.invoice)
                .joinedload(Invoice.customer),
            )
            .filter(
                or_(
                    Dispute.invoice.has(
                        Invoice.customer_id == customer_id
                    ),
                    Dispute.payment.has(
                        Payment.invoice.has(
                            Invoice.customer_id == customer_id
                        )
                    ),
                )
            )
        )

        query = apply_filters(
            query=query,
            filters={Dispute.status: status},
        )

        return paginate_query(
            query=query,
            page=page,
            limit=limit,
            order_by=Dispute.id.desc(),
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer disputes") from exc


def get_customer_dispute_by_id(
    db: Session,
    customer_id: int,
    dispute_id: int,
) -> Dispute | None:
    try:
        dispute = (
            db.query(Dispute)
            .options(
                joinedload(Dispute.invoice).joinedload(
                    Invoice.customer
                ),
                joinedload(Dispute.payment)
                .joinedload(Payment.invoice)
                .joinedload(Invoice.customer),
            )
            .filter(
                Dispute.id == dispute_id,
                or_(
                    Dispute.invoice.has(
                        Invoice.customer_id == customer_id
                    ),
                    Dispute.payment.has(
                        Payment.invoice.has(
                            Invoice.customer_id == customer_id
                        )
                    ),
                ),
            )
            .first()
        )

        return dispute

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer dispute") from exc