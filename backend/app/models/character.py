"""Characterverse profiles, relationships, and spoiler-aware AI Character Chat."""

import uuid
from typing import Optional

from sqlalchemy import (
    Boolean,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, GUID
from app.models.enums import ContentCategory, RelationshipType
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Character(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Fictional character belonging to an author, optionally linked to a universe/novel."""

    __tablename__ = "characters"

    creator_id: Mapped[uuid.UUID] = mapped_column(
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
    novel_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("novels.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    home_location_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(),
        ForeignKey("world_locations.id", ondelete="SET NULL"),
        nullable=True,
    )

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    age: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    role_in_story: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    appearance: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    personality: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    speaking_style: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    background: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    motivations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    strengths: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    weaknesses: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    secrets: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    fears: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    goals: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    development_arc: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    knowledge_boundaries: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    portrait_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_favourite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    creator: Mapped["User"] = relationship(back_populates="characters")  # type: ignore[name-defined]


class CharacterRelationship(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Directed or mutual relationship edge between two characters."""

    __tablename__ = "character_relationships"
    __table_args__ = (
        UniqueConstraint(
            "source_character_id",
            "target_character_id",
            "relationship_type",
            name="uq_character_relationship_edge",
        ),
    )

    source_character_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("characters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    target_character_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("characters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    relationship_type: Mapped[RelationshipType] = mapped_column(
        SAEnum(RelationshipType, name="relationship_type"),
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    spoiler_chapter: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class CharacterConversation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Non-canonical, spoiler-aware chat session with a fictional character."""

    __tablename__ = "character_conversations"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    character_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("characters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(200), default="Character Dialogue", nullable=False)
    reader_chapter_progress: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    spoilers_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="conversation_content_category"),
        default=ContentCategory.NON_CANONICAL,
        nullable=False,
    )

    messages: Mapped[list["ConversationMessage"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
    )


class ConversationMessage(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Single turn in an AI character conversation (strictly non-canonical)."""

    __tablename__ = "conversation_messages"

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        GUID(),
        ForeignKey("character_conversations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    sender_role: Mapped[str] = mapped_column(String(24), nullable=False)  # 'user' | 'character'
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_category: Mapped[ContentCategory] = mapped_column(
        SAEnum(ContentCategory, name="message_content_category"),
        default=ContentCategory.NON_CANONICAL,
        nullable=False,
    )

    conversation: Mapped[CharacterConversation] = relationship(back_populates="messages")
