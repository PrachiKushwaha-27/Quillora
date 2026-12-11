"""Pydantic v2 request and response schemas for authentication and user profiles."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import AccountPersona, UserRole


class UserRegister(BaseModel):
    """Registration payload for creating a unified Reader + Writer account."""

    email: EmailStr
    username: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=2, max_length=100)
    persona: AccountPersona = AccountPersona.BOTH
    favorite_genres: list[str] = Field(default_factory=list, max_length=8)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        return value.strip().lower()


class UserLogin(BaseModel):
    """Login payload accepting email or username plus password."""

    identifier: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    """Token refresh payload."""

    refresh_token: str = Field(min_length=10)


class UserProfileOut(BaseModel):
    """Public and personal literary profile fields."""

    model_config = ConfigDict(from_attributes=True)

    display_name: str
    pen_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    persona: AccountPersona
    favorite_genres: list[str]
    preferred_theme: str
    reading_streak_days: int
    writing_streak_days: int
    daily_word_goal: int


class UserProfileUpdate(BaseModel):
    """Editable profile preferences for the signed-in user."""

    display_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    pen_name: Optional[str] = Field(default=None, max_length=100)
    bio: Optional[str] = Field(default=None, max_length=1200)
    persona: Optional[AccountPersona] = None
    favorite_genres: Optional[list[str]] = Field(default=None, max_length=8)
    preferred_theme: Optional[str] = Field(default=None, pattern=r"^(dark|light)$")
    daily_word_goal: Optional[int] = Field(default=None, ge=100, le=20000)


class UserOut(BaseModel):
    """Authenticated user representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    username: str
    role: UserRole
    is_active: bool
    created_at: datetime
    profile: UserProfileOut


class TokenResponse(BaseModel):
    """JWT access + refresh token bundle with user context."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserOut
