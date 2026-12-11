"""User accounts, public profiles, follower graph, and notifications."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, GUID
from app.models.enums import AccountPersona, UserRole
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Core authenticated account supporting unified Reader + Writer access."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role"),
        default=UserRole.USER,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    profile: Mapped["UserProfile"] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    novels: Mapped[list["Novel"]] = relationship(  # type: ignore[name-defined]
        back_populates="author",
        cascade="all, delete-orphan",
    )
    universes: Mapped[list["FictionalUniverse"]] = relationship(  # type: ignore[name-defined]
        back_populates="creator",
        cascade="all, delete-orphan",
    )
    characters: Mapped[list["Character"]] = relationship(  # type: ignore[name-defined]
        back_populates="creator",
        cascade="all, delete-orphan",
    )


class UserProfile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Public literary profile, persona, theme preferences, and streaks."""

    __tablename__ = "user_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    pen_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    persona: Mapped[AccountPersona] = mapped_column(
        SAEnum(AccountPersona, name="account_persona"),
        default=AccountPersona.BOTH,
        nullable=False,
    )
    favorite_genres: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    preferred_theme: Mapped[str] = mapped_column(String(24), default="dark", nullable=False)
    reading_streak_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    writing_streak_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    daily_word_goal: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)

    user: Mapped[User] = relationship(back_populates="profile")


class Follower(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Author/reader following relationships."""

    __tablename__ = "followers"
    __table_args__ = (
        UniqueConstraint("follower_id", "following_id", name="uq_follower_pair"),
    )

    follower_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    following_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )


class Notification(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """User notifications for publications, reviews, comments, and followers."""

    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    link_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
