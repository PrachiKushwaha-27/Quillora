"""Community, reviews, comments, likes, challenges, categories, and moderation reports."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, GUID
from app.models.enums import ContentCategory, ReportStatus
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Category(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Platform literary genre/category managed by Administrators."""

    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(96), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Review(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Reader rating & review attached to a published novel (never mutates canonical story)."""

    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("user_id", "novel_id", name="uq_review_user_novel"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    novel_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)


class Comment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Chapter discussion or reader theory stored separately from canonical text."""

    __tablename__ = "comments"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    novel_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    chapter_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=True,
    )
    parent_comment_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("comments.id", ondelete="CASCADE"),
        nullable=True,
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    is_theory: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Like(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Polymorphic like on a novel, chapter, or review."""

    __tablename__ = "likes"
    __table_args__ = (
        UniqueConstraint("user_id", "target_type", "target_id", name="uq_like_user_target"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    target_type: Mapped[str] = mapped_column(String(32), nullable=False)  # novel | chapter | review
    target_id: Mapped[uuid.UUID] = mapped_column(GUID(), index=True, nullable=False)


class WritingChallenge(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Daily prompts, first-line challenges, and creative writing exercises."""

    __tablename__ = "writing_challenges"

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    challenge_type: Mapped[str] = mapped_column(String(64), default="daily_prompt", nullable=False)
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    starts_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ends_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class ChallengeSubmission(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """User submission to a writing challenge (strictly non-canonical sandbox work)."""

    __tablename__ = "challenge_submissions"

    challenge_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("writing_challenges.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="submission_content_category"),
        default=ContentCategory.NON_CANONICAL,
        nullable=False,
    )


class ContentReport(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """User-submitted moderation report reviewed by Administrators."""

    __tablename__ = "content_reports"

    reporter_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    target_type: Mapped[str] = mapped_column(String(32), nullable=False)
    target_id: Mapped[uuid.UUID] = mapped_column(GUID(), index=True, nullable=False)
    reason: Mapped[str] = mapped_column(String(160), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[ReportStatus] = mapped_column(
        SAEnum(ReportStatus, name="report_status"),
        default=ReportStatus.OPEN,
        nullable=False,
    )
    reviewed_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
