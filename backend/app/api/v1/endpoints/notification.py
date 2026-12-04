from typing import Literal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import require_role
from app.db.database import get_db
from app.models import User
from app.schemas import (
    NotificationCreate,
    NotificationResponse,
    NotificationListResponse,
)
from app.services.notification_service import (
    create_notification,
    get_notifications,
    get_notification_by_id,
    retry_notification,
)
from app.utils.response import global_response_format


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)



@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_notification_endpoint(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
):
    try:
        notification = create_notification(
            db=db,
            customer_id=notification_data.customer_id,
            notification_type=notification_data.notification_type,
            subject=notification_data.subject,
            message=notification_data.message,
            invoice_id=notification_data.invoice_id,
            payment_id=notification_data.payment_id,
            dispute_id=notification_data.dispute_id,
        )

        response_data = NotificationResponse.model_validate(
            notification
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_201_CREATED,
            status_message="Notification created successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Customer not found"
            else status.HTTP_400_BAD_REQUEST
        )

        return global_response_format(
            status_value=False,
            data={},
            status_code=error_code,
            status_message=error_message,
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Notification creation failed",
        )



@router.get("/")
def get_notifications_endpoint(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    notification_status: Literal[
        "Pending",
        "Sent",
        "Failed",
    ] | None = Query(default=None, alias="status"),
    notification_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        result = get_notifications(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=notification_status,
            notification_type=notification_type,
        )

        response_data = NotificationListResponse(
            items=[
                NotificationResponse.model_validate(item)
                for item in result["items"]
            ],
            pagination=result["pagination"],
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Notifications retrieved successfully",
        )

    except ValueError as exc:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_400_BAD_REQUEST,
            status_message=str(exc),
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve notifications",
        )


@router.post("/{notification_id}/retry")
def retry_notification_endpoint(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
):
    try:
        notification = retry_notification(
            db=db,
            notification_id=notification_id,
        )

        response_data = NotificationResponse.model_validate(
            notification
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Notification retry completed",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Notification not found"
            else status.HTTP_400_BAD_REQUEST
        )

        return global_response_format(
            status_value=False,
            data={},
            status_code=error_code,
            status_message=error_message,
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retry notification",
        )


@router.get("/{notification_id}")
def get_notification_by_id_endpoint(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        notification = get_notification_by_id(
            db=db,
            notification_id=notification_id,
        )

        response_data = NotificationResponse.model_validate(
            notification
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Notification retrieved successfully",
        )

    except ValueError as exc:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_404_NOT_FOUND,
            status_message=str(exc),
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve notification",
        )
