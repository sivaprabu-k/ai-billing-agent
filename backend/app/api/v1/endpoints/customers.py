from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import require_role
from app.db.database import get_db
from app.models import User
from app.schemas import (
    CustomerCreate,
    CustomerRegister,
    CustomerUpdate,
    CustomerResponse,
    CustomerListResponse,
    CustomerDashboardResponse,
    RefundResponse,
    DisputeResponse,
)
from app.services.customer_service import (
    create_customer,
    register_customer,
    verify_customer_email,
    get_customer_by_id,
    update_customer,
    delete_customer,
    get_customers,
)
from app.utils.response import global_response_format
from app.services.customer_auth_service import (
    login_customer,
    refresh_customer_access_token,
    logout_customer,
)
from app.schemas.auth import LoginRequest, RefreshTokenRequest
from fastapi.security import HTTPAuthorizationCredentials
from app.api.dependencies import (
    require_role,
    get_current_customer,
    bearer_scheme,
)
from app.models import Customer
from app.utils.security import decode_access_token
from app.services.customer_dashboard_service import get_customer_dashboard
from app.services.customer_dispute_service import (
    get_customer_disputes,
    get_customer_dispute_by_id,
)

router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_customer_endpoint(
    customer_data: CustomerRegister,
    db: Session = Depends(get_db),
):
    try:
        customer, email_sent = register_customer(
            db=db,
            customer_data=customer_data,
        )

        customer_response = CustomerResponse.model_validate(
            customer
        )

        if email_sent:
            message = (
                "Customer registered successfully. "
                "Please verify your email."
            )
        else:
            message = (
                "Customer registered successfully, but "
                "verification email could not be sent. "
                "Please try again later."
            )

        return global_response_format(
            status_value=True,
            data=customer_response.model_dump(mode="json"),
            status_code=status.HTTP_201_CREATED,
            status_message=message,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Customer registration failed",
        )


@router.get("/verify-email")
def verify_customer_email_endpoint(
    token: str,
    db: Session = Depends(get_db),
):
    try:
        customer = verify_customer_email(
            db=db,
            token=token,
        )

        return global_response_format(
            status_value=True,
            data={
                "customer_id": customer.id,
                "customer_code": customer.customer_code,
                "email": customer.email,
                "is_email_verified": customer.is_email_verified,
            },
            status_code=status.HTTP_200_OK,
            status_message="Email verified successfully. You can now log in.",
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
            status_message="Email verification failed",
        )


@router.post("/login", status_code=status.HTTP_200_OK)
def customer_login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
):
    try:
        customer, access_token, refresh_token = login_customer(
            db=db,
            login_data=login_data,
        )

        return global_response_format(
            status_value=True,
            data={
                "customer": {
                    "id": customer.id,
                    "customer_code": customer.customer_code,
                    "name": customer.name,
                    "email": customer.email,
                    "plan": customer.plan,
                },
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
            },
            status_code=status.HTTP_200_OK,
            status_message="Customer login successful",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Customer login failed",
        )


@router.post("/refresh", status_code=status.HTTP_200_OK)
def customer_refresh(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    try:
        access_token = refresh_customer_access_token(
            db=db,
            refresh_token=refresh_data.refresh_token,
        )

        return global_response_format(
            status_value=True,
            data={
                "access_token": access_token,
                "token_type": "bearer",
            },
            status_code=status.HTTP_200_OK,
            status_message="Customer access token refreshed successfully",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Customer token refresh failed",
        )


@router.post("/logout", status_code=status.HTTP_200_OK)
def customer_logout(
    current_customer: Customer = Depends(get_current_customer),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    try:
        payload = decode_access_token(credentials.credentials)
        session_id = UUID(payload["sid"])

        logout_customer(
            db=db,
            session_id=session_id,
            customer_id=current_customer.id,
        )

        return global_response_format(
            status_value=True,
            data={},
            status_code=status.HTTP_200_OK,
            status_message="Customer logged out successfully",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Customer logout failed",
        )


@router.get("/me", status_code=status.HTTP_200_OK)
def get_my_customer_profile(
    current_customer: Customer = Depends(get_current_customer),
):
    customer_response = CustomerResponse.model_validate(current_customer)

    return global_response_format(
        status_value=True,
        data=customer_response.model_dump(mode="json"),
        status_code=status.HTTP_200_OK,
        status_message="Customer profile retrieved successfully",
    )


@router.get("/dashboard", status_code=status.HTTP_200_OK)
def get_customer_dashboard_endpoint(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):
    try:
        result = get_customer_dashboard(
            db=db,
            customer_id=current_customer.id,
        )

        dashboard_response = CustomerDashboardResponse.model_validate(
            result
        )

        return global_response_format(
            status_value=True,
            data=dashboard_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Customer dashboard retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve customer dashboard",
        )

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_customer_endpoint(
    customer_data: CustomerCreate,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        customer = create_customer(
            db=db,
            customer_data=customer_data,
        )

        customer_response = CustomerResponse.model_validate(customer)

        return global_response_format(
            status_value=True,
            data=customer_response.model_dump(mode="json"),
            status_code=status.HTTP_201_CREATED,
            status_message="Customer created successfully",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Customer creation failed",
        )


@router.get("/")
def list_customers_endpoint(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, max_length=100),
    status_filter: Literal["Active", "Inactive"] | None = Query(
        default=None,
        alias="status",
    ),
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        result = get_customers(
            db=db,
            page=page,
            limit=limit,
            search=search,
            status=status_filter,
        )

        customers_response = CustomerListResponse.model_validate(result)

        return global_response_format(
            status_value=True,
            data=customers_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Customers retrieved successfully",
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
            status_message="Failed to retrieve customers",
        )


@router.get("/{customer_id}")
def get_customer_endpoint(
    customer_id: int,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff", "Support Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        customer = get_customer_by_id(
            db=db,
            customer_id=customer_id,
        )

        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found",
            )

        customer_response = CustomerResponse.model_validate(customer)

        return global_response_format(
            status_value=True,
            data=customer_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Customer retrieved successfully",
        )

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Failed to retrieve customer",
        )


@router.patch("/{customer_id}")
def update_customer_endpoint(
    customer_id: int,
    customer_data: CustomerUpdate,
    current_user: User = Depends(
        require_role("Admin", "Billing Staff")
    ),
    db: Session = Depends(get_db),
):
    try:
        customer = update_customer(
            db=db,
            customer_id=customer_id,
            customer_data=customer_data,
        )

        customer_response = CustomerResponse.model_validate(customer)

        return global_response_format(
            status_value=True,
            data=customer_response.model_dump(mode="json"),
            status_code=status.HTTP_200_OK,
            status_message="Customer updated successfully",
        )

    except ValueError as exc:
        error_message = str(exc)

        error_status = (
            status.HTTP_409_CONFLICT
            if error_message == "Customer email already exists"
            else status.HTTP_404_NOT_FOUND
            if error_message == "Customer not found"
            else status.HTTP_400_BAD_REQUEST
        )

        raise HTTPException(
            status_code=error_status,
            detail=error_message,
        ) from exc

    except RuntimeError:
        return global_response_format(
            status_value=False,
            data={},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            status_message="Customer update failed",
        )


@router.delete("/{customer_id}")
def delete_customer_endpoint(
    customer_id: int,
    current_user: User = Depends(
        require_role("Admin")
    ),
    db: Session = Depends(get_db),
):
    try:
        delete_customer(
            db=db,
            customer_id=customer_id,
        )

        return global_response_format(
            status_value=True,
            data={},
            status_code=status.HTTP_200_OK,
            status_message="Customer deactivated successfully",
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
            status_message="Customer deactivation failed",
        )
