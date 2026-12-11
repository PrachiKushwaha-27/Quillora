"""Reader's Corner models: shelves, reading progress, bookmarks, highlights, quotes, lists."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, GUID
from app.models.enums import ReadingShelf
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class ReadingProgress(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tracks a reader's shelf status and exact progress in a novel."""

    __tablename__ = "reading_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "novel_id", name="uq_reading_progress_user_novel"),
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
    current_chapter_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("chapters.id", ondelete="SET NULL"),
        nullable=True,
    )
    current_chapter_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    progress_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    shelf: Mapped[ReadingShelf] = mapped_column(
        SAEnum(ReadingShelf, name="reading_shelf"),
        default=ReadingShelf.CURRENTLY_READING,
        nullable=False,
    )
    is_favourite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Bookmark(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Reader bookmark within a specific canonical chapter."""

    __tablename__ = "bookmarks"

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
    chapter_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False,
    )
    position_offset: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    label: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)


class Highlight(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Reader passage highlight and private margin note."""

    __tablename__ = "highlights"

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
    chapter_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False,
    )
    selected_text: Mapped[str] = mapped_column(Text, nullable=False)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    color_tag: Mapped[str] = mapped_column(String(24), default="gold", nullable=False)


class FavouriteQuote(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Saved literary quote attributed to a novel/character."""

    __tablename__ = "favourite_quotes"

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
        ForeignKey("chapters.id", ondelete="SET NULL"),
        nullable=True,
    )
    quote_text: Mapped[str] = mapped_column(Text, nullable=False)
    speaker_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)


class ReadingList(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Curated public or private collection of novels."""

    __tablename__ = "reading_lists"

    owner_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    items: Mapped[list["ReadingListItem"]] = relationship(
        back_populates="reading_list",
        cascade="all, delete-orphan",
    )


class ReadingListItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Join entry connecting a novel to a curated reading list."""

    __tablename__ = "reading_list_items"
    __table_args__ = (
        UniqueConstraint("reading_list_id", "novel_id", name="uq_reading_list_novel"),
    )

    reading_list_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("reading_lists.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    novel_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    reading_list: Mapped[ReadingList] = relationship(back_populates="items")
