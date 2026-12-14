
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
import jwt
from app.utils.security import decode_refresh_token
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models import Customer, CustomerSession
from app.schemas import LoginRequest

from app.utils.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
)

from app.config import settings


def login_customer(
    db: Session,
    login_data: LoginRequest,
) -> tuple[Customer, str, str]:
    try:
        email = str(login_data.email).lower()

        customer = (
            db.query(Customer)
            .filter(Customer.email == email)
            .first()
        )

        if not customer or not customer.hashed_password:
            raise ValueError("Invalid email or password")

        if not verify_password(
            login_data.password,
            customer.hashed_password,
        ):
            raise ValueError("Invalid email or password")

        if customer.status != "Active":
            raise ValueError("Customer account is inactive")

        if not customer.is_email_verified:
            raise ValueError("Please verify your email before logging in")

        session_id = str(uuid4())

        access_token = create_access_token(
            subject=str(customer.id),
            session_id=session_id,
        )

        refresh_token = create_refresh_token(
            subject=str(customer.id),
            session_id=session_id,
        )

        refresh_token_expires_at = (
            datetime.now(timezone.utc)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )

        customer_session = CustomerSession(
            id=UUID(session_id),
            customer_id=customer.id,
            refresh_token_hash=hash_refresh_token(refresh_token),
            expires_at=refresh_token_expires_at,
        )

        db.add(customer_session)
        db.commit()

        return customer, access_token, refresh_token

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Customer login failed") from exc


def refresh_customer_access_token(
    db: Session,
    refresh_token: str,
) -> str:
    try:
        payload = decode_refresh_token(refresh_token)

        customer_id = int(payload["sub"])
        session_id = UUID(payload["sid"])

        customer_session = (
            db.query(CustomerSession)
            .filter(
                CustomerSession.id == session_id,
                CustomerSession.customer_id == customer_id,
            )
            .with_for_update()
            .first()
        )

        if not customer_session:
            raise ValueError("Invalid refresh session")

        if customer_session.revoked_at is not None:
            raise ValueError("Refresh session has been revoked")

        if customer_session.expires_at <= datetime.now(timezone.utc):
            raise ValueError("Refresh session has expired")

        if customer_session.refresh_token_hash != hash_refresh_token(
            refresh_token
        ):
            raise ValueError("Invalid refresh token")

        customer = (
            db.query(Customer)
            .filter(Customer.id == customer_id)
            .first()
        )

        if (
            not customer
            or customer.status != "Active"
            or not customer.is_email_verified
        ):
            raise ValueError("Customer account is unavailable")

        return create_access_token(
            subject=str(customer.id),
            session_id=str(customer_session.id),
        )

    except (ValueError, jwt.InvalidTokenError, KeyError, TypeError) as exc:
        raise ValueError("Invalid or expired refresh token") from exc

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Customer access token refresh failed") from exc


def logout_customer(
    db: Session,
    session_id: UUID,
    customer_id: int,
) -> None:
    try:
        customer_session = (
            db.query(CustomerSession)
            .filter(
                CustomerSession.id == session_id,
                CustomerSession.customer_id == customer_id,
            )
            .first()
        )

        if not customer_session:
            raise ValueError("Session not found")

        if customer_session.revoked_at is None:
            customer_session.revoked_at = datetime.now(timezone.utc)
            db.commit()

    except ValueError:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Customer logout failed") from exc