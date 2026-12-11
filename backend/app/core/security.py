"""JWT authentication, bcrypt password hashing, RBAC, and ownership/canonical guards."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Callable

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.enums import ContentCategory, PublicationState, UserRole
from app.models.user import User

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_v1_prefix}/auth/login")


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt with an automatic salt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))


def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    role: str,
) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "type": token_type,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(user_id: uuid.UUID, role: UserRole) -> str:
    """Issue a short-lived JWT access token."""
    return _create_token(
        subject=str(user_id),
        token_type="access",
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        role=role.value,
    )


def create_refresh_token(user_id: uuid.UUID, role: UserRole) -> str:
    """Issue a longer-lived JWT refresh token."""
    return _create_token(
        subject=str(user_id),
        token_type="refresh",
        expires_delta=timedelta(days=settings.refresh_token_expire_days),
        role=role.value,
    )


def decode_token(token: str, expected_type: str = "access") -> dict:
    """Decode and validate a JWT token's signature, expiry, and token type."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise credentials_error from exc

    if payload.get("type") != expected_type or not payload.get("sub"):
        raise credentials_error
    return payload


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the currently authenticated active user from Bearer token."""
    payload = decode_token(token, expected_type="access")
    try:
        user_id = uuid.UUID(payload["sub"])
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
        ) from exc

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or deactivated",
        )
    return user


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:
    """Role-based access control dependency."""

    def _guard(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this action",
            )
        return current_user

    return _guard


def assert_owner_and_mutable(
    *,
    owner_id: uuid.UUID,
    actor_id: uuid.UUID,
    is_locked: bool = False,
    content_category: ContentCategory = ContentCategory.DRAFT,
    publication_state: PublicationState = PublicationState.PRIVATE_DRAFT,
) -> None:
    """Enforce author ownership and canonical published-edition immutability.

    Guarantees:
    - Users cannot modify another author's private drafts or published works.
    - Published canonical editions/chapters are permanently immutable; authors must
      create a new draft edition to revise without overwriting published history.
    """
    if owner_id != actor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the original author can access or modify this manuscript",
        )
    if (
        is_locked
        or content_category == ContentCategory.CANONICAL
        or publication_state != PublicationState.PRIVATE_DRAFT
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Canonical published editions are immutable. Create a new revision "
                "edition to make edits without altering the original published story."
            ),
        )
