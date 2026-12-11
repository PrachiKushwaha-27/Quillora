"""Fictional universes, locations, world rules, timelines, events, and RAG Story Memory."""

import uuid
from typing import Optional

from sqlalchemy import Enum as SAEnum, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, EmbeddingVector, GUID
from app.models.enums import ContentCategory
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class FictionalUniverse(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Interconnected fictional universe created by an author."""

    __tablename__ = "fictional_universes"

    creator_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    tagline: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    genre: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    magic_or_science_overview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    political_system: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cultures_and_traditions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    organizations: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    cover_image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    creator: Mapped["User"] = relationship(back_populates="universes")  # type: ignore[name-defined]
    locations: Mapped[list["WorldLocation"]] = relationship(
        back_populates="universe",
        cascade="all, delete-orphan",
    )
    rules: Mapped[list["WorldRule"]] = relationship(
        back_populates="universe",
        cascade="all, delete-orphan",
    )
    timelines: Mapped[list["StoryTimeline"]] = relationship(
        back_populates="universe",
        cascade="all, delete-orphan",
    )


class WorldLocation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Kingdoms, cities, landmarks, and regions inside a fictional universe."""

    __tablename__ = "world_locations"

    universe_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("fictional_universes.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    parent_location_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("world_locations.id", ondelete="SET NULL"),
        nullable=True,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    location_type: Mapped[str] = mapped_column(String(64), default="city", nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    map_coordinates: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    universe: Mapped[FictionalUniverse] = relationship(back_populates="locations")


class WorldRule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Established magic laws, scientific constraints, or societal rules."""

    __tablename__ = "world_rules"

    universe_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("fictional_universes.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(64), default="lore", nullable=False)
    rule_text: Mapped[str] = mapped_column(Text, nullable=False)
    is_canonical: Mapped[bool] = mapped_column(default=True, nullable=False)

    universe: Mapped[FictionalUniverse] = relationship(back_populates="rules")


class StoryTimeline(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Chronological timeline for a universe or novel."""

    __tablename__ = "story_timelines"

    universe_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("fictional_universes.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    novel_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="SET NULL"),
        nullable=True,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    era_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    universe: Mapped[FictionalUniverse] = relationship(back_populates="timelines")
    events: Mapped[list["StoryEvent"]] = relationship(
        back_populates="timeline",
        cascade="all, delete-orphan",
    )


class StoryEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Discrete historical or narrative event anchored in a timeline."""

    __tablename__ = "story_events"

    timeline_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("story_timelines.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    location_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("world_locations.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    era_label: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    chronological_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    chapter_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="content_category"),
        default=ContentCategory.DRAFT,
        nullable=False,
    )

    timeline: Mapped[StoryTimeline] = relationship(back_populates="events")


class AIMemoryRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """RAG memory chunk storing canonical/draft lore, summaries, objects, and mysteries."""

    __tablename__ = "ai_memory_records"
    __table_args__ = (
        Index("ix_ai_memory_scope", "novel_id", "universe_id", "content_category"),
    )

    owner_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    universe_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("fictional_universes.id", ondelete="CASCADE"),
        nullable=True,
    )
    novel_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="CASCADE"),
        nullable=True,
    )
    memory_type: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    chapter_number_ref: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="content_category"),
        default=ContentCategory.DRAFT,
        nullable=False,
    )
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    embedding: Mapped[Optional[list[float]]] = mapped_column(EmbeddingVector(768), nullable=True)
