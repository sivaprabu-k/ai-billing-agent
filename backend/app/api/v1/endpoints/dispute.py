from typing import Literal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_customer, require_role
from app.db.database import get_db
from app.models import User
from app.schemas import (
    DisputeCreate,
    DisputeResponse,
    DisputeStatusUpdate,
    DisputeCommentCreate,
    DisputeResolution,
    DisputeRejection,
    DisputeHistoryResponse,
    DisputeListResponse,
    DisputeHistoryListResponse,
)
from app.services.dispute_service import (
    create_dispute,
    get_disputes,
    get_dispute_by_id,
    update_dispute_status,
    resolve_dispute,
    reject_dispute,
    add_dispute_comment,
    get_dispute_history,
)
from app.utils.response import global_response_format
from app.models.customer import Customer
from app.services.customer_dispute_service import(
    get_customer_dispute_by_id,
    get_customer_disputes
) 


router = APIRouter(
    prefix="/disputes",
    tags=["Disputes"],
)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_dispute_endpoint(
    dispute_data: DisputeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        dispute = create_dispute(
            db=db,
            dispute_data=dispute_data,
            created_by=current_user.id,
        )

        response_data = DisputeResponse.model_validate(
            dispute
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_201_CREATED,
            status_message="Dispute created successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        if error_message in (
            "Invoice not found",
            "Payment not found",
        ):
            error_code = status.HTTP_404_NOT_FOUND
        else:
            error_code = status.HTTP_400_BAD_REQUEST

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
            status_message="Dispute creation failed",
        )


@router.get("/")
def get_disputes_endpoint(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = None,
    dispute_status: Literal[
        "Open",
        "Under Review",
        "Resolved",
        "Rejected",
    ] | None = Query(default=None, alias="status"),
    invoice_id: int | None = Query(default=None, gt=0),
    payment_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        result = get_disputes(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=dispute_status,
            invoice_id=invoice_id,
            payment_id=payment_id,
        )

        response_data = DisputeListResponse(
            items=[
                DisputeResponse.model_validate(item)
                for item in result["items"]
            ],
            pagination=result["pagination"],
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Disputes retrieved successfully",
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
            status_message="Failed to retrieve disputes",
        )


@router.patch("/{dispute_id}/status")
def update_dispute_status_endpoint(
    dispute_id: int,
    status_data: DisputeStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
):
    try:
        dispute = update_dispute_status(
            db=db,
            dispute_id=dispute_id,
            new_status=status_data.status,
            changed_by=current_user.id,
            comment=status_data.comment,
        )

        response_data = DisputeResponse.model_validate(
            dispute
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Dispute status updated successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Dispute not found"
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
            status_message="Failed to update dispute status",
        )


@router.patch("/{dispute_id}/resolve")
def resolve_dispute_endpoint(
    dispute_id: int,
    resolution_data: DisputeResolution,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
):
    try:
        dispute = resolve_dispute(
            db=db,
            dispute_id=dispute_id,
            resolution=resolution_data.resolution,
            resolved_by=current_user.id,
        )

        response_data = DisputeResponse.model_validate(
            dispute
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Dispute resolved successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Dispute not found"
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
            status_message="Failed to resolve dispute",
        )


@router.patch("/{dispute_id}/reject")
def reject_dispute_endpoint(
    dispute_id: int,
    rejection_data: DisputeRejection,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
):
    try:
        dispute = reject_dispute(
            db=db,
            dispute_id=dispute_id,
            reason=rejection_data.reason,
            rejected_by=current_user.id,
        )

        response_data = DisputeResponse.model_validate(
            dispute
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Dispute rejected successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Dispute not found"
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
            status_message="Failed to reject dispute",
        )


@router.post("/{dispute_id}/comments")
def add_dispute_comment_endpoint(
    dispute_id: int,
    comment_data: DisputeCommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        history = add_dispute_comment(
            db=db,
            dispute_id=dispute_id,
            comment=comment_data.comment,
            created_by=current_user.id,
        )

        response_data = DisputeHistoryResponse.model_validate(
            history
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_201_CREATED,
            status_message="Dispute comment added successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Dispute not found"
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
            status_message="Failed to add dispute comment",
        )


@router.get("/{dispute_id}/history")
def get_dispute_history_endpoint(
    dispute_id: int,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        result = get_dispute_history(
            db=db,
            dispute_id=dispute_id,
            page=page,
            limit=limit,
        )

        response_data = DisputeHistoryListResponse(
            items=[
                DisputeHistoryResponse.model_validate(item)
                for item in result["items"]
            ],
            pagination=result["pagination"],
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Dispute history retrieved successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_code = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Dispute not found"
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
            status_message="Failed to retrieve dispute history",
        )


@router.get(
    "/customer",
    status_code=status.HTTP_200_OK,
)
def get_my_disputes_endpoint(
    page: int = 1,
    limit: int = 10,
    dispute_status: str | None = None,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        result = get_customer_disputes(
            db=db,
            customer_id=current_customer.id,
            page=page,
            limit=limit,
            status=dispute_status,
        )

        dispute_responses = [
            DisputeResponse.model_validate(dispute).model_dump(
                mode="json"
            )
            for dispute in result["items"]
        ]

        return global_response_format(
            status_value=True,
            data={
                "items": dispute_responses,
                "pagination": result["pagination"],
            },
            status_code=status.HTTP_200_OK,
            status_message="Customer disputes retrieved successfully",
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
            status_message="Failed to retrieve customer disputes",
        )


@router.get(
    "/customer/{dispute_id}",
    status_code=status.HTTP_200_OK,
)
def get_my_dispute_details_endpoint(
    dispute_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        dispute = get_customer_dispute_by_id(
            db=db,
            customer_id=current_customer.id,
            dispute_id=dispute_id,
        )

        if dispute is None:
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_404_NOT_FOUND,
                status_message="Dispute not found",
            )

        dispute_response = DisputeResponse.model_validate(
            dispute
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=dispute_response,
            status_code=status.HTTP_200_OK,
            status_message="Customer dispute details retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve customer dispute",
        )


@router.get("/{dispute_id}")
def get_dispute_by_id_endpoint(
    dispute_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
):
    try:
        dispute = get_dispute_by_id(
            db=db,
            dispute_id=dispute_id,
        )

        response_data = DisputeResponse.model_validate(
            dispute
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=response_data,
            status_code=status.HTTP_200_OK,
            status_message="Dispute retrieved successfully",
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
            status_message="Failed to retrieve dispute",
        )