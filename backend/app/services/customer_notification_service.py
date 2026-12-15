from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from app.models import Notification
from app.utils.query_helpers import (
    apply_filters,
    paginate_query,
)


def get_customer_notifications(
    db: Session,
    customer_id: int,
    page: int = 1,
    limit: int = 10,
    status: str | None = None,
) -> dict:
    try:
        allowed_statuses = (
            "Pending",
            "Sent",
            "Failed",
        )

        if status and status not in allowed_statuses:
            raise ValueError("Invalid notification status")

        query = (
            db.query(Notification)
            .options(
                joinedload(Notification.customer)
            )
            .filter(
                Notification.customer_id == customer_id
            )
        )

        query = apply_filters(
            query=query,
            filters={
                Notification.status: status,
            },
        )

        return paginate_query(
            query=query,
            page=page,
            limit=limit,
            order_by=Notification.created_at.desc(),
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer notifications") from exc


def get_customer_notification_by_id(
    db: Session,
    customer_id: int,
    notification_id: int,
) -> Notification | None:
    try:
        notification = (
            db.query(Notification)
            .options(
                joinedload(Notification.customer)
            )
            .filter(
                Notification.id == notification_id,
                Notification.customer_id == customer_id,
            )
            .first()
        )

        return notification

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer notification") from exc