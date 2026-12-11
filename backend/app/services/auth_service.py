"""Authentication and profile management business logic."""

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.enums import UserRole
from app.models.user import User, UserProfile
from app.schemas.auth import TokenResponse, UserLogin, UserOut, UserProfileUpdate, UserRegister

settings = get_settings()


def _build_token_response(user: User) -> TokenResponse:
    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
        expires_in_minutes=settings.access_token_expire_minutes,
        user=UserOut.model_validate(user),
    )


def register_user(db: Session, payload: UserRegister) -> TokenResponse:
    """Create a new unified Reader + Writer account and its literary profile."""
    normalized_email = payload.email.strip().lower()
    existing = db.scalar(
        select(User).where(
            or_(User.email == normalized_email, User.username == payload.username)
        )
    )
    if existing is not None:
        conflict_field = "email" if existing.email == normalized_email else "username"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An account with that {conflict_field} already exists",
        )

    user = User(
        email=normalized_email,
        username=payload.username,
        password_hash=hash_password(payload.password),
        role=UserRole.USER,
        last_login_at=datetime.now(timezone.utc),
    )
    profile = UserProfile(
        user=user,
        display_name=payload.display_name.strip(),
        persona=payload.persona,
        favorite_genres=payload.favorite_genres,
    )
    db.add(user)
    db.add(profile)
    db.commit()
    db.refresh(user)
    return _build_token_response(user)


def authenticate_user(db: Session, payload: UserLogin) -> TokenResponse:
    """Authenticate by email or username and return fresh JWT tokens."""
    identifier = payload.identifier.strip().lower()
    user = db.scalar(
        select(User)
        .options(joinedload(User.profile))
        .where(or_(User.email == identifier, User.username == identifier))
    )
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/username or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated",
        )

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return _build_token_response(user)


def refresh_tokens(db: Session, refresh_token: str) -> TokenResponse:
    """Validate a refresh token and issue rotated access & refresh tokens."""
    payload = decode_token(refresh_token, expected_type="refresh")
    try:
        user_id = uuid.UUID(payload["sub"])
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token subject",
        ) from exc

    user = db.scalar(
        select(User).options(joinedload(User.profile)).where(User.id == user_id)
    )
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    return _build_token_response(user)


def update_user_profile(
    db: Session,
    user: User,
    updates: UserProfileUpdate,
) -> UserOut:
    """Update the authenticated user's profile and theme/goal preferences."""
    if user.profile is None:
        user.profile = UserProfile(user_id=user.id, display_name=user.username)

    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user.profile, field, value)

    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)
