from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_customer, require_role
from app.db.database import get_db
from app.models import User
from app.schemas import (
    PaymentCreate,
    PaymentResponse,
    PaymentListResponse,
    PaymentSummary,
)
from app.services.payment_service import (
    record_payment,
    get_payment_by_id,
    get_payments,
    get_invoice_payments,
    get_invoice_payment_summary,
)
from app.utils.response import global_response_format
from app.services.customer_payment_service import(
    get_customer_payments,
    get_customer_payment_by_id,
)
from app.models.customer import Customer


router = APIRouter(
    prefix="/payments",
    tags=["Payments"],
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def record_payment_endpoint(
    payment_data: PaymentCreate,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        payment = record_payment(
            db=db,
            payment_data=payment_data,
        )

        payment_response = PaymentResponse.model_validate(payment)

        return global_response_format(
            status_value=True,
            data=payment_response.model_dump(mode="json"),
            status_code=status.HTTP_201_CREATED,
            status_message="Payment recorded successfully",
        )

    except ValueError as exc:
        if str(exc) == "Invoice not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        if str(exc) == "Payment reference already exists":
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


@router.get("/")
def get_payments_endpoint(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    payment_status: Literal[
        "Successful",
        "Failed",
        "Pending",
    ] | None = Query(default=None, alias="status"),
    invoice_id: int | None = Query(default=None, gt=0),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        result = get_payments(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=payment_status,
            invoice_id=invoice_id,
        )

        payment_responses = [
            PaymentResponse.model_validate(payment).model_dump(
                mode="json"
            )
            for payment in result["items"]
        ]

        response_data = PaymentListResponse(
            items=payment_responses,
            pagination=result["pagination"],
        )

        return global_response_format(
            status_value=True,
            data=response_data.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Payments retrieved successfully",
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
            status_message="Failed to retrieve payments",
        )


@router.get("/invoice/{invoice_id}")
def get_invoice_payments_endpoint(
    invoice_id: int,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    payment_status: Literal[
        "Successful",
        "Failed",
        "Pending",
    ] | None = Query(default=None, alias="status"),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        result = get_invoice_payments(
            db=db,
            invoice_id=invoice_id,
            page=page,
            limit=limit,
            search=search,
            status=payment_status,
        )

        payment_responses = [
            PaymentResponse.model_validate(payment).model_dump(
                mode="json"
            )
            for payment in result["items"]
        ]

        response_data = PaymentListResponse(
            items=payment_responses,
            pagination=result["pagination"],
        )

        return global_response_format(
            status_value=True,
            data=response_data.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Invoice payments retrieved successfully",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve invoice payments",
        )


@router.get("/invoice/{invoice_id}/summary")
def get_invoice_payment_summary_endpoint(
    invoice_id: int,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        summary = get_invoice_payment_summary(
            db=db,
            invoice_id=invoice_id,
        )

        summary_response = PaymentSummary.model_validate(summary)

        return global_response_format(
            status_value=True,
            data=summary_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Invoice payment summary retrieved successfully",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve invoice payment summary",
        )


@router.get("/customer", status_code=status.HTTP_200_OK,)
def get_my_payments_endpoint(
    page: int = 1,
    limit: int = 10,
    payment_status: str | None = None,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        result = get_customer_payments(
            db=db,
            customer_id=current_customer.id,
            page=page,
            limit=limit,
            status=payment_status,
        )

        payment_responses = [
            PaymentResponse.model_validate(payment).model_dump(
                mode="json"
            )
            for payment in result["items"]
        ]

        return global_response_format(
            status_value=True,
            data={
                "items": payment_responses,
                "pagination": result["pagination"],
            },
            status_code=status.HTTP_200_OK,
            status_message="Customer payments retrieved successfully",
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
            status_message="Failed to retrieve customer payments",
        )


@router.get(
    "/customer/{payment_id}",
    status_code=status.HTTP_200_OK,
)
def get_my_payment_details_endpoint(
    payment_id: int,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        payment = get_customer_payment_by_id(
            db=db,
            customer_id=current_customer.id,
            payment_id=payment_id,
        )

        if payment is None:
            return global_response_format(
                status_value=False,
                data={},
                status_code=status.HTTP_404_NOT_FOUND,
                status_message="Payment not found",
            )

        payment_response = PaymentResponse.model_validate(
            payment
        ).model_dump(mode="json")

        return global_response_format(
            status_value=True,
            data=payment_response,
            status_code=status.HTTP_200_OK,
            status_message="Customer payment details retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve customer payment",
        )


@router.get("/{payment_id}")
def get_payment_by_id_endpoint(
    payment_id: int,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        payment = get_payment_by_id(
            db=db,
            payment_id=payment_id,
        )

        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found",
            )

        payment_response = PaymentResponse.model_validate(payment)

        return global_response_format(
            status_value=True,
            data=payment_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Payment retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve payment",
        )