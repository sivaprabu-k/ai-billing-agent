from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from app.models import Refund, Payment, Invoice
from app.utils.query_helpers import (
    apply_filters,
    paginate_query,
)


def get_customer_refunds(
    db: Session,
    customer_id: int,
    page: int = 1,
    limit: int = 10,
    status: str | None = None,
) -> dict:

    try:
        allowed_statuses = (
            "Pending",
            "Successful",
            "Failed",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid refund status")

        query = (
            db.query(Refund)
            .join(Refund.payment)
            .join(Payment.invoice)
            .options(
                joinedload(Refund.payment)
            )
            .filter(
                Invoice.customer_id == customer_id
            )
        )

        query = apply_filters(
            query=query,
            filters={
                Refund.status: status,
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
        raise RuntimeError("Failed to retrieve customer refunds") from exc


def get_customer_refund_by_id(
    db: Session,
    customer_id: int,
    refund_id: int,
) -> Refund | None:
    try:
        refund = (
            db.query(Refund)
            .join(Refund.payment)
            .join(Payment.invoice)
            .options(joinedload(Refund.payment))
            .filter(
                Refund.id == refund_id,
                Invoice.customer_id == customer_id,
            )
            .first()
        )

        return refund

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer refund") from exc