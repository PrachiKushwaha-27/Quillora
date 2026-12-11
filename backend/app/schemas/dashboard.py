"""Pydantic schemas for the personalized Phase 1 Dashboard and Health endpoints."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.enums import ContentCategory, PublicationState, ReadingShelf


class HealthOut(BaseModel):
    """Service readiness payload."""

    status: str
    app_name: str
    environment: str
    database_dialect: str
    ai_configured: bool


class NovelSummaryCard(BaseModel):
    """Compact novel preview used in Continue Writing / Continue Reading / Recent Novels."""

    id: uuid.UUID
    title: str
    genre: str
    publication_state: PublicationState
    content_category: ContentCategory
    word_count_total: int
    updated_at: datetime
    progress_percent: Optional[float] = None
    current_chapter_number: Optional[int] = None
    shelf: Optional[ReadingShelf] = None


class UniverseSummaryCard(BaseModel):
    """Compact fictional universe preview for the dashboard."""

    id: uuid.UUID
    name: str
    tagline: Optional[str] = None
    genre: Optional[str] = None
    location_count: int = 0
    rule_count: int = 0


class CharacterSummaryCard(BaseModel):
    """Compact character card for Favourite Characters on the dashboard."""

    id: uuid.UUID
    name: str
    role_in_story: Optional[str] = None
    novel_id: Optional[uuid.UUID] = None
    universe_id: Optional[uuid.UUID] = None


class AISuggestionCard(BaseModel):
    """Contextual creative writing suggestion surfaced on the dashboard."""

    title: str
    category: str
    description: str
    action_label: str
    target_route: str


class DailyPromptOut(BaseModel):
    """Daily creative literary prompt."""

    title: str
    challenge_type: str
    prompt_text: str


class ReadingStatsOut(BaseModel):
    """Aggregated reading & writing metrics for the signed-in user."""

    novels_written: int
    published_novels: int
    total_words_written: int
    books_in_library: int
    completed_books: int
    reading_streak_days: int
    writing_streak_days: int
    daily_word_goal: int
    saved_quotes_count: int


class DashboardSummaryOut(BaseModel):
    """Complete personalized Phase 1 Dashboard payload."""

    welcome_heading: str
    welcome_subtitle: str
    continue_writing: list[NovelSummaryCard]
    continue_reading: list[NovelSummaryCard]
    recent_novels: list[NovelSummaryCard]
    universes: list[UniverseSummaryCard]
    favourite_characters: list[CharacterSummaryCard]
    ai_suggestions: list[AISuggestionCard]
    stats: ReadingStatsOut
    daily_prompt: DailyPromptOut
