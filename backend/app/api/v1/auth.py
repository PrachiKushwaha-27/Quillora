"""Authentication, token refresh, and profile endpoints."""

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.auth import (
    RefreshRequest,
    TokenResponse,
    UserLogin,
    UserOut,
    UserProfileUpdate,
    UserRegister,
)
from app.services.auth_service import (
    authenticate_user,
    refresh_tokens,
    register_user,
    update_user_profile,
)

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new NovelNest Reader & Writer account",
)
@limiter.limit(settings.rate_limit_auth)
def register(
    request: Request,  # noqa: ARG001 - required by slowapi
    payload: UserRegister,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return register_user(db, payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Sign in with email or username",
)
@limiter.limit(settings.rate_limit_auth)
def login(
    request: Request,  # noqa: ARG001 - required by slowapi
    payload: UserLogin,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return authenticate_user(db, payload)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Rotate access and refresh JWT tokens",
)
def refresh(
    payload: RefreshRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return refresh_tokens(db, payload.refresh_token)


@router.get("/me", response_model=UserOut, summary="Get current authenticated user")
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)


@router.patch(
    "/profile",
    response_model=UserOut,
    summary="Update authenticated user's profile and theme preferences",
)
def patch_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserOut:
    return update_user_profile(db, current_user, payload)
