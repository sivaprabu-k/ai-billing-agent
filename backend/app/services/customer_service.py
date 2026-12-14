from uuid import uuid4
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.models import Customer
from app.schemas import (
    CustomerCreate,
    CustomerUpdate,
    CustomerRegister,
)
from app.utils.security import hash_password
from app.utils.query_helpers import (
    apply_search,
    apply_filters,
    paginate_query,
)
from datetime import datetime, timedelta, timezone

from app.models import CustomerEmailVerification
from app.config import settings
from app.services.email_service import send_email
from app.utils.security import (
    hash_password,
    generate_email_verification_token,
    hash_email_verification_token,
)


def create_customer(
    db: Session,
    customer_data: CustomerCreate,
) -> Customer:

    try:
        email = str(customer_data.email).lower()

        existing_customer = (
            db.query(Customer)
            .filter(func.lower(Customer.email) == email)
            .first()
        )

        if existing_customer:
            raise ValueError("Customer email already exists")

        new_customer = Customer(
            customer_code=f"T{uuid4().hex[:19]}",
            name=customer_data.name,
            email=email,
            plan=customer_data.plan,
        )

        db.add(new_customer)
        db.flush()

        new_customer.customer_code = (
            f"CUS-{new_customer.id + 1000:04d}"
        )

        db.commit()
        db.refresh(new_customer)

        return new_customer

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Customer creation failed") from exc



def register_customer(
    db: Session,
    customer_data: CustomerRegister,
) -> tuple[Customer, bool]:

    try:
        email = str(customer_data.email).lower()

        existing_customer = (
            db.query(Customer)
            .filter(func.lower(Customer.email) == email)
            .first()
        )

        if existing_customer:
            raise ValueError("Customer email already exists")

        new_customer = Customer(
            customer_code=f"T{uuid4().hex[:19]}",
            name=customer_data.name,
            email=email,
            hashed_password=hash_password(customer_data.password),
            plan=customer_data.plan,
            is_email_verified=False,
        )

        db.add(new_customer)
        db.flush()

        new_customer.customer_code = (
            f"CUS-{new_customer.id + 1000:04d}"
        )

        verification_token = generate_email_verification_token()

        token_hash = hash_email_verification_token(
            verification_token
        )

        expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS
        )

        verification = CustomerEmailVerification(
            customer_id=new_customer.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        db.add(verification)

        db.commit()
        db.refresh(new_customer)

        verification_link = (
            f"{settings.CUSTOMER_PORTAL_URL.rstrip('/')}"
            f"/customer/verify-email?token={verification_token}"
        )

        subject = "Verify Your Customer Account"

        message = (
            f"Hello {new_customer.name},\n\n"
            "Thank you for registering with us.\n\n"
            "Please verify your email address by clicking "
            "the link below:\n\n"
            f"{verification_link}\n\n"
            f"This link expires in "
            f"{settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS} hours.\n\n"
            "If you did not create this account, "
            "please ignore this email."
        )

        email_sent = True

        try:
            send_email(
                recipient=email,
                subject=subject,
                message=message,
            )
        except RuntimeError:
            email_sent = False

        return new_customer, email_sent

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError(
            "Customer registration failed"
        ) from exc


def verify_customer_email(
    db: Session,
    token: str,
) -> Customer:

    try:
        token_hash = hash_email_verification_token(token)

        verification = (
            db.query(CustomerEmailVerification)
            .filter(
                CustomerEmailVerification.token_hash == token_hash
            )
            .with_for_update()
            .first()
        )

        if not verification:
            raise ValueError("Invalid verification token")

        if verification.verified_at is not None:
            raise ValueError("Email verification token already used")

        current_time = datetime.now(timezone.utc)

        if verification.expires_at <= current_time:
            raise ValueError("Email verification token has expired")

        customer = (
            db.query(Customer)
            .filter(Customer.id == verification.customer_id)
            .first()
        )

        if not customer:
            raise ValueError("Customer account not found")

        if customer.is_email_verified:
            raise ValueError("Customer email is already verified")

        customer.is_email_verified = True
        verification.verified_at = current_time

        db.commit()
        db.refresh(customer)

        return customer

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError(
            "Customer email verification failed"
        ) from exc


def get_customer_by_id(
    db: Session,
    customer_id: int,
) -> Customer | None:

    try:
        return (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .first()
        )

    except SQLAlchemyError as exc:
        raise RuntimeError("Failed to retrieve customer") from exc


def update_customer(
    db: Session,
    customer_id: int,
    customer_data: CustomerUpdate,
) -> Customer:

    try:
        customer = (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .first()
        )

        if not customer:
            raise ValueError("Customer not found")

        update_data = customer_data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        if not update_data:
            raise ValueError("No valid fields provided for update")

        if "email" in update_data:
            email = str(update_data["email"]).lower()

            existing_customer = (
                db.query(Customer)
                .filter(
                    func.lower(Customer.email) == email,
                    Customer.id != customer_id,
                )
                .first()
            )

            if existing_customer:
                raise ValueError("Customer email already exists")

            update_data["email"] = email

        for field, value in update_data.items():
            setattr(customer, field, value)

        db.commit()
        db.refresh(customer)

        return customer

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Customer update failed") from exc


def delete_customer(
    db: Session,
    customer_id: int,
) -> Customer:

    try:
        customer = (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .first()
        )

        if not customer:
            raise ValueError("Customer not found")

        customer.status = "Inactive"

        db.commit()
        db.refresh(customer)

        return customer

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Customer deletion failed") from exc



def get_customers(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
) -> dict:

    try:
        if status and status not in ("Active", "Inactive"):
            raise ValueError("Invalid customer status")

        query = db.query(Customer)

        query = apply_search(
            query=query,
            search=search,
            search_fields=[
                Customer.name,
                Customer.email,
                Customer.customer_code,
            ],
        )

        query = apply_filters(
            query=query,
            filters={
                Customer.status: status,
            },
        )

        return paginate_query(
            query=query,
            page=page,
            limit=limit,
            order_by=Customer.id.desc(),
        )

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to retrieve customers") from exc

