"""ORM model registry so SQLAlchemy metadata discovers every table."""

from app.models.character import (
    Character,
    CharacterConversation,
    CharacterRelationship,
    ConversationMessage,
)
from app.models.community import (
    Category,
    ChallengeSubmission,
    Comment,
    ContentReport,
    Like,
    Review,
    WritingChallenge,
)
from app.models.novel import (
    Chapter,
    ChapterSummary,
    ChapterVersion,
    Novel,
    NovelEdition,
)
from app.models.reader import (
    Bookmark,
    FavouriteQuote,
    Highlight,
    ReadingList,
    ReadingListItem,
    ReadingProgress,
)
from app.models.universe import (
    AIMemoryRecord,
    FictionalUniverse,
    StoryEvent,
    StoryTimeline,
    WorldLocation,
    WorldRule,
)
from app.models.user import Follower, Notification, User, UserProfile

__all__ = [
    "User",
    "UserProfile",
    "Follower",
    "Notification",
    "FictionalUniverse",
    "WorldLocation",
    "WorldRule",
    "StoryTimeline",
    "StoryEvent",
    "AIMemoryRecord",
    "Novel",
    "NovelEdition",
    "Chapter",
    "ChapterSummary",
    "ChapterVersion",
    "Character",
    "CharacterRelationship",
    "CharacterConversation",
    "ConversationMessage",
    "ReadingProgress",
    "Bookmark",
    "Highlight",
    "FavouriteQuote",
    "ReadingList",
    "ReadingListItem",
    "Category",
    "Review",
    "Comment",
    "Like",
    "WritingChallenge",
    "ChallengeSubmission",
    "ContentReport",
]
