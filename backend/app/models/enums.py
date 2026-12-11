"""Domain enumerations enforcing NovelNest's story integrity and roles."""

from enum import Enum


class UserRole(str, Enum):
    """Account-level authorization roles.

    Standard users (`USER`) operate as both Readers and Writers through a single account.
    `ADMIN` grants platform moderation and category management capabilities.
    """

    USER = "user"
    ADMIN = "admin"


class AccountPersona(str, Enum):
    """Preferred creative focus shown on a user's profile and dashboard."""

    READER = "reader"
    WRITER = "writer"
    BOTH = "both"


class ContentCategory(str, Enum):
    """Strict three-tier separation required across all AI and story records.

    CANONICAL: Official content approved and published by the author.
    DRAFT: Unpublished author-controlled manuscript content.
    NON_CANONICAL: AI-generated hypothetical scenarios, roleplay, and what-if explorations.
    """

    CANONICAL = "canonical"
    DRAFT = "draft"
    NON_CANONICAL = "non_canonical"


class PublicationState(str, Enum):
    """Lifecycle state for novels and their immutable editions."""

    PRIVATE_DRAFT = "private_draft"
    PUBLISHED_CANONICAL = "published_canonical"
    ARCHIVED_EDITION = "archived_edition"


class RelationshipType(str, Enum):
    """Supported interpersonal dynamics in Characterverse."""

    FRIEND = "friend"
    ENEMY = "enemy"
    FAMILY = "family"
    ROMANTIC = "romantic"
    RIVAL = "rival"
    MENTOR = "mentor"
    ALLY = "ally"
    OTHER = "other"


class ReadingShelf(str, Enum):
    """Personal bookshelf states in Reader's Corner."""

    CURRENTLY_READING = "currently_reading"
    WANT_TO_READ = "want_to_read"
    COMPLETED = "completed"
    FAVOURITE = "favourite"


class ReportStatus(str, Enum):
    """Moderation workflow states for Administrator review."""

    OPEN = "open"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"
