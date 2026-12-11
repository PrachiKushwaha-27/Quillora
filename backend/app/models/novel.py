"""Novels, immutable published editions, chapters, summaries, and version history."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, GUID
from app.models.enums import ContentCategory, PublicationState
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Novel(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Top-level literary work owned strictly by a single author."""

    __tablename__ = "novels"

    author_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    universe_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("fictional_universes.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    slug: Mapped[str] = mapped_column(String(240), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    genre: Mapped[str] = mapped_column(String(80), default="Literary Fiction", nullable=False)
    writing_tone: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    target_audience: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    central_theme: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    outline: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    cover_image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    publication_state: Mapped[PublicationState] = mapped_column(
        SAEnum(PublicationState, name="publication_state"),
        default=PublicationState.PRIVATE_DRAFT,
        index=True,
        nullable=False,
    )
    word_count_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    author: Mapped["User"] = relationship(back_populates="novels")  # type: ignore[name-defined]
    editions: Mapped[list["NovelEdition"]] = relationship(
        back_populates="novel",
        cascade="all, delete-orphan",
    )
    chapters: Mapped[list["Chapter"]] = relationship(
        back_populates="novel",
        cascade="all, delete-orphan",
    )


class NovelEdition(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Versioned edition of a novel.

    Published editions (`is_locked=True`, `content_category=CANONICAL`) are immutable:
    readers cannot edit them, AI cannot alter them, and subsequent author revisions
    create a new edition while preserving archived published editions intact.
    """

    __tablename__ = "novel_editions"
    __table_args__ = (
        UniqueConstraint("novel_id", "edition_number", name="uq_novel_edition_number"),
    )

    novel_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    edition_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    edition_label: Mapped[str] = mapped_column(String(120), default="First Edition", nullable=False)
    publication_state: Mapped[PublicationState] = mapped_column(
        SAEnum(PublicationState, name="edition_publication_state"),
        default=PublicationState.PRIVATE_DRAFT,
        nullable=False,
    )
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="edition_content_category"),
        default=ContentCategory.DRAFT,
        nullable=False,
    )
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    canonical_ending_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    novel: Mapped[Novel] = relationship(back_populates="editions")
    chapters: Mapped[list["Chapter"]] = relationship(back_populates="edition")


class Chapter(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual chapter belonging to a novel and edition."""

    __tablename__ = "chapters"
    __table_args__ = (
        Index("ix_chapter_novel_order", "novel_id", "edition_id", "chapter_number"),
    )

    novel_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    edition_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("novel_editions.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    chapter_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    content_html: Mapped[str] = mapped_column(Text, default="", nullable=False)
    content_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    character_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="chapter_content_category"),
        default=ContentCategory.DRAFT,
        nullable=False,
    )
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    novel: Mapped[Novel] = relationship(back_populates="chapters")
    edition: Mapped[Optional[NovelEdition]] = relationship(back_populates="chapters")
    summaries: Mapped[list["ChapterSummary"]] = relationship(
        back_populates="chapter",
        cascade="all, delete-orphan",
    )
    versions: Mapped[list["ChapterVersion"]] = relationship(
        back_populates="chapter",
        cascade="all, delete-orphan",
    )


class ChapterSummary(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """AI-generated or author-curated chapter summary used for continuity and RAG."""

    __tablename__ = "chapter_summaries"

    chapter_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    summary_text: Mapped[str] = mapped_column(Text, nullable=False)
    key_events: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="summary_content_category"),
        default=ContentCategory.DRAFT,
        nullable=False,
    )

    chapter: Mapped[Chapter] = relationship(back_populates="summaries")


class ChapterVersion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Autosave / manual revision snapshot for Writer's Studio version history."""

    __tablename__ = "chapter_versions"

    chapter_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    content_html: Mapped[str] = mapped_column(Text, nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    note: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    chapter: Mapped[Chapter] = relationship(back_populates="versions")
