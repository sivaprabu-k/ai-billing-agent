from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy.exc import SQLAlchemyError
from app.models import Invoice
from app.utils.query_helpers import (
    apply_filters,
    paginate_query,
)


def get_customer_invoices(
    db: Session,
    customer_id: int,
    page: int = 1,
    limit: int = 10,
    status: str | None = None,
) -> dict:

    try:
        allowed_statuses = (
            "Draft",
            "Issued",
            "Paid",
            "Partially Paid",
            "Overdue",
            "Cancelled",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid invoice status")

        query = (
            db.query(Invoice)
            .options(
                joinedload(Invoice.customer),
                selectinload(Invoice.items),
            )
            .filter(Invoice.customer_id == customer_id)
        )

        query = apply_filters(
            query=query,
            filters={
                Invoice.status: status,
            },
        )

        return paginate_query(
            query=query,
            page=page,
            limit=limit,
            order_by=Invoice.id.desc(),
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve customer invoices"
        ) from exc


def get_customer_invoice_by_id(
    db: Session,
    customer_id: int,
    invoice_id: int,
) -> Invoice | None:

    try:
        invoice = (
            db.query(Invoice)
            .options(
                joinedload(Invoice.customer),
                selectinload(Invoice.items),
            )
            .filter(
                Invoice.id == invoice_id,
                Invoice.customer_id == customer_id,
            )
            .first()
        )

        return invoice

    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Failed to retrieve customer invoice"
        ) from exc