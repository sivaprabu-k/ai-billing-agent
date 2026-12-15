from typing import Literal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_customer, require_role
from app.db.database import get_db
from app.models import User, Customer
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
from app.services.customer_notification_service import (
    get_customer_notifications,
    get_customer_notification_by_id,
)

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


@router.get("/customer", status_code=status.HTTP_200_OK,)
def get_my_notifications_endpoint(
    page: int = 1,
    limit: int = 10,
    notification_status: str | None = None,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        result = get_customer_notifications(
            db=db,
            customer_id=current_customer.id,
            page=page,
            limit=limit,
            status=notification_status,
        )

        notification_responses = [
            NotificationResponse.model_validate(
                notification
            ).model_dump(mode="json")
            for notification in result["items"]
        ]

        return global_response_format(
            status_value=True,
            data={
                "items": notification_responses,
                "pagination": result["pagination"],
            },
            status_code=status.HTTP_200_OK,
            status_message="Customer notifications retrieved successfully",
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
            status_message="Failed to retrieve customer notifications",
        )


@router.get("/customer/{notification_id}", status_code=status.HTTP_200_OK,)
def get_my_notification_details_endpoint(
    notification_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        notification = get_customer_notification_by_id(
            db=db,
            customer_id=current_customer.id,
            notification_id=notification_id,
        )

        if notification is None:
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_404_NOT_FOUND,
                status_message="Notification not found",
            )

        response_data = NotificationResponse.model_validate(
            notification
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Customer notification details retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve customer notification",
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
