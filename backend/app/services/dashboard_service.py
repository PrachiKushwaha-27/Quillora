"""Personalized Phase 1 Dashboard aggregation and daily prompt retrieval."""

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.character import Character
from app.models.community import WritingChallenge
from app.models.enums import ContentCategory, PublicationState, ReadingShelf
from app.models.novel import Novel
from app.models.reader import FavouriteQuote, ReadingProgress
from app.models.universe import FictionalUniverse, WorldLocation, WorldRule
from app.models.user import User
from app.schemas.dashboard import (
    AISuggestionCard,
    CharacterSummaryCard,
    DailyPromptOut,
    DashboardSummaryOut,
    NovelSummaryCard,
    ReadingStatsOut,
    UniverseSummaryCard,
)

DEFAULT_PROMPTS = [
    {
        "title": "The Unwritten Cartography",
        "challenge_type": "daily_prompt",
        "prompt_text": (
            "Write a scene where a cartographer discovers a city on an ancient map "
            "that disappears whenever the lamp beside it is extinguished."
        ),
    },
    {
        "title": "First-Line Spark",
        "challenge_type": "first_line",
        "prompt_text": (
            "Begin a chapter with: 'Everyone in the archive knew the bells only rang "
            "when someone lied inside the vault.'"
        ),
    },
    {
        "title": "Echoes of an Oath",
        "challenge_type": "dialogue",
        "prompt_text": (
            "Compose a dialogue between a mentor and apprentice where neither speaks "
            "the secret they are both protecting."
        ),
    },
]


def _ensure_daily_challenge(db: Session) -> WritingChallenge:
    """Ensure at least one active writing prompt exists in the database."""
    active = db.scalars(
        select(WritingChallenge).where(WritingChallenge.is_active.is_(True))
    ).all()
    if not active:
        for item in DEFAULT_PROMPTS:
            db.add(WritingChallenge(**item, is_active=True))
        db.commit()
        active = db.scalars(
            select(WritingChallenge).where(WritingChallenge.is_active.is_(True))
        ).all()

    day_index = datetime.now(timezone.utc).timetuple().tm_yday % len(active)
    return active[day_index]


def build_dashboard_summary(db: Session, user: User) -> DashboardSummaryOut:
    """Aggregate personalized dashboard sections strictly scoped to the user."""
    profile = user.profile
    display_name = profile.display_name if profile else user.username

    # Author's drafts and published novels
    authored_novels = db.scalars(
        select(Novel)
        .where(Novel.author_id == user.id)
        .order_by(Novel.updated_at.desc())
        .limit(10)
    ).all()

    continue_writing: list[NovelSummaryCard] = []
    recent_novels: list[NovelSummaryCard] = []
    for novel in authored_novels:
        is_published = novel.publication_state == PublicationState.PUBLISHED_CANONICAL
        card = NovelSummaryCard(
            id=novel.id,
            title=novel.title,
            genre=novel.genre,
            publication_state=novel.publication_state,
            content_category=(
                ContentCategory.CANONICAL if is_published else ContentCategory.DRAFT
            ),
            word_count_total=novel.word_count_total,
            updated_at=novel.updated_at,
        )
        recent_novels.append(card)
        if not is_published and len(continue_writing) < 4:
            continue_writing.append(card)

    # Reader's active reading progress
    progress_rows = db.execute(
        select(ReadingProgress, Novel)
        .join(Novel, ReadingProgress.novel_id == Novel.id)
        .where(
            ReadingProgress.user_id == user.id,
            ReadingProgress.shelf == ReadingShelf.CURRENTLY_READING,
        )
        .order_by(ReadingProgress.updated_at.desc())
        .limit(4)
    ).all()

    continue_reading = [
        NovelSummaryCard(
            id=novel.id,
            title=novel.title,
            genre=novel.genre,
            publication_state=novel.publication_state,
            content_category=ContentCategory.CANONICAL,
            word_count_total=novel.word_count_total,
            updated_at=progress.updated_at,
            progress_percent=progress.progress_percent,
            current_chapter_number=progress.current_chapter_number,
            shelf=progress.shelf,
        )
        for progress, novel in progress_rows
    ]

    # Fictional universes owned by the user
    universes_rows = db.scalars(
        select(FictionalUniverse)
        .where(FictionalUniverse.creator_id == user.id)
        .order_by(FictionalUniverse.updated_at.desc())
        .limit(4)
    ).all()
    universes = []
    for uni in universes_rows:
        loc_count = db.scalar(
            select(func.count(WorldLocation.id)).where(WorldLocation.universe_id == uni.id)
        ) or 0
        rule_count = db.scalar(
            select(func.count(WorldRule.id)).where(WorldRule.universe_id == uni.id)
        ) or 0
        universes.append(
            UniverseSummaryCard(
                id=uni.id,
                name=uni.name,
                tagline=uni.tagline,
                genre=uni.genre,
                location_count=int(loc_count),
                rule_count=int(rule_count),
            )
        )

    # Favourite characters
    fav_characters_rows = db.scalars(
        select(Character)
        .where(Character.creator_id == user.id)
        .order_by(Character.is_favourite.desc(), Character.updated_at.desc())
        .limit(6)
    ).all()
    favourite_characters = [
        CharacterSummaryCard(
            id=char.id,
            name=char.name,
            role_in_story=char.role_in_story,
            novel_id=char.novel_id,
            universe_id=char.universe_id,
        )
        for char in fav_characters_rows
    ]

    # Aggregated counts
    novels_written = db.scalar(
        select(func.count(Novel.id)).where(Novel.author_id == user.id)
    ) or 0
    published_novels = db.scalar(
        select(func.count(Novel.id)).where(
            Novel.author_id == user.id,
            Novel.publication_state == PublicationState.PUBLISHED_CANONICAL,
        )
    ) or 0
    total_words_written = db.scalar(
        select(func.coalesce(func.sum(Novel.word_count_total), 0)).where(
            Novel.author_id == user.id
        )
    ) or 0
    books_in_library = db.scalar(
        select(func.count(ReadingProgress.id)).where(ReadingProgress.user_id == user.id)
    ) or 0
    completed_books = db.scalar(
        select(func.count(ReadingProgress.id)).where(
            ReadingProgress.user_id == user.id,
            ReadingProgress.shelf == ReadingShelf.COMPLETED,
        )
    ) or 0
    saved_quotes_count = db.scalar(
        select(func.count(FavouriteQuote.id)).where(FavouriteQuote.user_id == user.id)
    ) or 0

    stats = ReadingStatsOut(
        novels_written=int(novels_written),
        published_novels=int(published_novels),
        total_words_written=int(total_words_written),
        books_in_library=int(books_in_library),
        completed_books=int(completed_books),
        reading_streak_days=profile.reading_streak_days if profile else 0,
        writing_streak_days=profile.writing_streak_days if profile else 0,
        daily_word_goal=profile.daily_word_goal if profile else 1000,
        saved_quotes_count=int(saved_quotes_count),
    )

    # Context-aware AI suggestions grounded in actual workspace state
    ai_suggestions: list[AISuggestionCard] = []
    if novels_written == 0:
        ai_suggestions.append(
            AISuggestionCard(
                title="Outline Your Debut Manuscript",
                category="Plot Architect",
                description=(
                    "Define your premise, tone, and central conflict in Writer's Studio "
                    "to generate an editable chapter blueprint."
                ),
                action_label="Open Writer's Studio",
                target_route="/studio",
            )
        )
    else:
        ai_suggestions.append(
            AISuggestionCard(
                title="Run Continuity & Memory Check",
                category="Story Integrity",
                description=(
                    "Verify character traits, world laws, and timeline events across your "
                    "draft chapters before publishing."
                ),
                action_label="Review Manuscripts",
                target_route="/studio",
            )
        )

    if len(universes) == 0:
        ai_suggestions.append(
            AISuggestionCard(
                title="Anchor Your Story in a Living World",
                category="World Builder",
                description=(
                    "Establish kingdoms, magic or scientific laws, and historical timelines "
                    "for Story Memory RAG retrieval."
                ),
                action_label="Build a Universe",
                target_route="/world-builder",
            )
        )
    else:
        ai_suggestions.append(
            AISuggestionCard(
                title="Expand Character Relationships",
                category="Characterverse",
                description=(
                    "Map rivalries, alliances, and spoiler-gated knowledge boundaries for "
                    "consistent dialogue."
                ),
                action_label="Open Characterverse",
                target_route="/characterverse",
            )
        )

    challenge = _ensure_daily_challenge(db)

    return DashboardSummaryOut(
        welcome_heading=f"Welcome back to the Athenaeum, {display_name}",
        welcome_subtitle="Every story has a world. Every world has a story.",
        continue_writing=continue_writing,
        continue_reading=continue_reading,
        recent_novels=recent_novels[:5],
        universes=universes,
        favourite_characters=favourite_characters,
        ai_suggestions=ai_suggestions,
        stats=stats,
        daily_prompt=DailyPromptOut(
            title=challenge.title,
            challenge_type=challenge.challenge_type,
            prompt_text=challenge.prompt_text,
        ),
    )
