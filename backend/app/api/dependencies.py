from datetime import datetime, timezone
from uuid import UUID
from dataclasses import dataclass
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models import User, UserSession, Customer, CustomerSession
from app.utils.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:

    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized_error

    try:
        payload = decode_access_token(credentials.credentials)

        user_id = int(payload["sub"])
        session_id = UUID(payload["sid"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        KeyError,
        TypeError,
    ):
        raise unauthorized_error

    user_session = (
        db.query(UserSession)
        .filter(
            UserSession.id == session_id,
            UserSession.user_id == user_id,
        )
        .first()
    )

    if not user_session:
        raise unauthorized_error

    if user_session.revoked_at is not None:
        raise unauthorized_error

    if user_session.expires_at <= datetime.now(timezone.utc):
        raise unauthorized_error

    user = db.query(User).filter(User.id == user_id).first()

    if not user or not user.is_active:
        raise unauthorized_error

    return user


def get_current_customer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Customer:

    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized_error

    try:
        payload = decode_access_token(credentials.credentials)

        customer_id = int(payload["sub"])
        session_id = UUID(payload["sid"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        KeyError,
        TypeError,
    ):
        raise unauthorized_error

    customer_session = (
        db.query(CustomerSession)
        .filter(
            CustomerSession.id == session_id,
            CustomerSession.customer_id == customer_id,
        )
        .first()
    )

    if not customer_session:
        raise unauthorized_error

    if customer_session.revoked_at is not None:
        raise unauthorized_error

    if customer_session.expires_at <= datetime.now(timezone.utc):
        raise unauthorized_error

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
        raise unauthorized_error

    return customer


def require_role(*allowed_roles: str):
    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:

        if not current_user.role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User role is not assigned",
            )

        if current_user.role.name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )

        return current_user

    return role_checker


@dataclass
class AuthenticatedPrincipal:
    principal_type: str
    user_id: int | None = None
    user_role: str | None = None
    customer_id: int | None = None


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthenticatedPrincipal:

    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized_error

    try:
        payload = decode_access_token(credentials.credentials)

        principal_id = int(payload["sub"])
        session_id = UUID(payload["sid"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        KeyError,
        TypeError,
    ):
        raise unauthorized_error

    # Check both session tables.
    user_session = (
        db.query(UserSession)
        .filter(
            UserSession.id == session_id,
            UserSession.user_id == principal_id,
        )
        .first()
    )

    customer_session = (
        db.query(CustomerSession)
        .filter(
            CustomerSession.id == session_id,
            CustomerSession.customer_id == principal_id,
        )
        .first()
    )

    # Reject ambiguous identity matches.
    if user_session and customer_session:
        raise unauthorized_error

    # Authenticate staff.
    if user_session:

        if (
            user_session.revoked_at is not None
            or user_session.expires_at <= datetime.now(timezone.utc)
        ):
            raise unauthorized_error

        user = (
            db.query(User)
            .filter(User.id == principal_id)
            .first()
        )

        if not user or not user.is_active:
            raise unauthorized_error

        if not user.role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User role is not assigned",
            )

        return AuthenticatedPrincipal(
            principal_type="staff",
            user_id=user.id,
            user_role=user.role.name,
        )

    # Authenticate customer.
    if customer_session:

        if (
            customer_session.revoked_at is not None
            or customer_session.expires_at <= datetime.now(timezone.utc)
        ):
            raise unauthorized_error

        customer = (
            db.query(Customer)
            .filter(Customer.id == principal_id)
            .first()
        )

        if (
            not customer
            or customer.status != "Active"
            or not customer.is_email_verified
        ):
            raise unauthorized_error

        return AuthenticatedPrincipal(
            principal_type="customer",
            customer_id=customer.id,
        )

    raise unauthorized_error