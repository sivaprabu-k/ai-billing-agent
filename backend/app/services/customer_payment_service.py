from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from app.models import Payment, Invoice
from app.utils.query_helpers import (
    apply_filters,
    paginate_query,
)


def get_customer_payments(
    db: Session,
    customer_id: int,
    page: int = 1,
    limit: int = 10,
    status: str | None = None,
) -> dict:

    try:
        allowed_statuses = (
            "Successful",
            "Failed",
            "Pending",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid payment status")

        query = (
            db.query(Payment)
            .join(Payment.invoice)
            .options(
                joinedload(Payment.invoice)
            )
            .filter(
                Invoice.customer_id == customer_id
            )
        )

        query = apply_filters(
            query=query,
            filters={
                Payment.status: status,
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
        raise RuntimeError("Failed to retrieve customer payments") from exc


def get_customer_payment_by_id(
    db: Session,
    customer_id: int,
    payment_id: int,
) -> Payment | None:

    try:
        payment = (
            db.query(Payment)
            .join(Payment.invoice)
            .options(
                joinedload(Payment.invoice)
            )
            .filter(
                Payment.id == payment_id,
                Invoice.customer_id == customer_id,
            )
            .first()
        )

        return payment

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer payment") from exc