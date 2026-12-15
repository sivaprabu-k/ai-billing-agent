from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_customer, require_role
from app.db.database import get_db
from app.models import User
from app.schemas import (
    RefundCreate,
    RefundStatusUpdate,
    RefundResponse,
    RefundListResponse,
)
from app.services.refund_service import (
    create_refund,
    update_refund_status,
    get_refund_by_id,
    get_refunds,
    get_payment_refunds,
)
from app.utils.response import global_response_format
from app.services.customer_refund_service import(
    get_customer_refunds,
    get_customer_refund_by_id,
)
from app.models.customer import Customer

router = APIRouter(
    prefix="/refunds",
    tags=["Refunds"],
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_refund_endpoint(
    refund_data: RefundCreate,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        refund = create_refund(
            db=db,
            refund_data=refund_data,
        )

        refund_response = RefundResponse.model_validate(refund)

        return global_response_format(
            status_value=True,
            data=refund_response.model_dump(mode="json"),
            status_code=status.HTTP_201_CREATED,
            status_message="Refund created successfully",
        )

    except ValueError as exc:
        if str(exc) == "Payment not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        if str(exc) == "Refund reference already exists":
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_409_CONFLICT,
                status_message=str(exc),
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Refund creation failed",
        )


@router.get("/")
def get_refunds_endpoint(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    refund_status: Literal[
        "Pending",
        "Successful",
        "Failed",
    ] | None = Query(default=None, alias="status"),
    payment_id: int | None = Query(default=None, gt=0),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        result = get_refunds(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=refund_status,
            payment_id=payment_id,
        )

        refund_responses = [
            RefundResponse.model_validate(refund).model_dump(
                mode="json"
            )
            for refund in result["items"]
        ]

        response_data = RefundListResponse(
            items=refund_responses,
            pagination=result["pagination"],
        )

        return global_response_format(
            status_value=True,
            data=response_data.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Refunds retrieved successfully",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve refunds",
        )


@router.get("/payment/{payment_id}")
def get_payment_refunds_endpoint(
    payment_id: int,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    refund_status: Literal[
        "Pending",
        "Successful",
        "Failed",
    ] | None = Query(default=None, alias="status"),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        result = get_payment_refunds(
            db=db,
            payment_id=payment_id,
            page=page,
            limit=limit,
            search=search,
            status=refund_status,
        )

        refund_responses = [
            RefundResponse.model_validate(refund).model_dump(
                mode="json"
            )
            for refund in result["items"]
        ]

        response_data = RefundListResponse(
            items=refund_responses,
            pagination=result["pagination"],
        )

        return global_response_format(
            status_value=True,
            data=response_data.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Payment refunds retrieved successfully",
        )

    except ValueError as exc:
        if str(exc) == "Payment not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve payment refunds",
        )


@router.patch("/{refund_id}/status")
def update_refund_status_endpoint(
    refund_id: int,
    refund_data: RefundStatusUpdate,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        refund = update_refund_status(
            db=db,
            refund_id=refund_id,
            new_status=refund_data.status,
        )

        refund_response = RefundResponse.model_validate(refund)

        return global_response_format(
            status_value=True,
            data=refund_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Refund status updated successfully",
        )

    except ValueError as exc:
        if str(exc) in ("Refund not found", "Payment not found"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Refund status update failed",
        )


@router.get("/customer", status_code=status.HTTP_200_OK,)
def get_my_refunds_endpoint(
    page: int = 1,
    limit: int = 10,
    refund_status: str | None = None,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        result = get_customer_refunds(
            db=db,
            customer_id=current_customer.id,
            page=page,
            limit=limit,
            status=refund_status,
        )

        refund_responses = [
            RefundResponse.model_validate(refund).model_dump(
                mode="json"
            )
            for refund in result["items"]
        ]

        return global_response_format(
            status_value=True,
            data={
                "items": refund_responses,
                "pagination": result["pagination"],
            },
            status_code=status.HTTP_200_OK,
            status_message="Customer refunds retrieved successfully",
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
            status_message="Failed to retrieve customer refunds",
        )


@router.get("/customer/{refund_id}", status_code=status.HTTP_200_OK,)
def get_my_refund_details_endpoint(
    refund_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        refund = get_customer_refund_by_id(
            db=db,
            customer_id=current_customer.id,
            refund_id=refund_id,
        )

        if refund is None:
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_404_NOT_FOUND,
                status_message="Refund not found",
            )

        refund_response = RefundResponse.model_validate(
            refund
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=refund_response,
            status_code=status.HTTP_200_OK,
            status_message="Customer refund details retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve customer refund",
        )


@router.get("/{refund_id}")
def get_refund_by_id_endpoint(
    refund_id: int,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        refund = get_refund_by_id(
            db=db,
            refund_id=refund_id,
        )

        if not refund:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Refund not found",
            )

        refund_response = RefundResponse.model_validate(refund)

        return global_response_format(
            status_value=True,
            data=refund_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Refund retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve refund",
        )