"""Phase 1 Foundation tests: schema, JWT auth, RBAC, canonical guards, and dashboard."""

import uuid

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.security import assert_owner_and_mutable, hash_password
from app.models.enums import ContentCategory, PublicationState, UserRole
from app.models.user import User, UserProfile
from app.services.ai.client import GeminiService


def test_all_core_tables_registered():
    expected_tables = {
        "users",
        "user_profiles",
        "followers",
        "notifications",
        "fictional_universes",
        "world_locations",
        "world_rules",
        "story_timelines",
        "story_events",
        "ai_memory_records",
        "novels",
        "novel_editions",
        "chapters",
        "chapter_summaries",
        "chapter_versions",
        "characters",
        "character_relationships",
        "character_conversations",
        "conversation_messages",
        "reading_progress",
        "bookmarks",
        "highlights",
        "favourite_quotes",
        "reading_lists",
        "reading_list_items",
        "categories",
        "reviews",
        "comments",
        "likes",
        "writing_challenges",
        "challenge_submissions",
        "content_reports",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))


def test_health_endpoint(client: TestClient):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["app_name"] == "NovelNest"


def test_register_login_refresh_and_profile(client: TestClient):
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "elena@novelnest.lit",
            "username": "ElenaVance",
            "password": "StrongPassword123!",
            "display_name": "Elena Vance",
            "persona": "both",
            "favorite_genres": ["Dark Fantasy", "Gothic Mystery"],
        },
    )
    assert reg_res.status_code == 201, reg_res.text
    reg_data = reg_res.json()
    assert reg_data["user"]["username"] == "elenavance"
    assert reg_data["user"]["role"] == "user"
    assert reg_data["user"]["profile"]["display_name"] == "Elena Vance"

    access_token = reg_data["access_token"]
    refresh_token = reg_data["refresh_token"]

    # Fetch current user
    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "elena@novelnest.lit"

    # Update profile
    patch_res = client.patch(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "pen_name": "E. V. Thorne",
            "preferred_theme": "light",
            "daily_word_goal": 1500,
        },
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["profile"]["pen_name"] == "E. V. Thorne"
    assert patch_res.json()["profile"]["preferred_theme"] == "light"
    assert patch_res.json()["profile"]["daily_word_goal"] == 1500

    # Login by username
    login_res = client.post(
        "/api/v1/auth/login",
        json={"identifier": "elenavance", "password": "StrongPassword123!"},
    )
    assert login_res.status_code == 200
    assert login_res.json()["access_token"]

    # Refresh token rotation
    refresh_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_res.status_code == 200
    assert refresh_res.json()["access_token"]


def test_dashboard_requires_auth_and_returns_personalized_data(client: TestClient):
    unauth = client.get("/api/v1/dashboard")
    assert unauth.status_code == 401

    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "julian@novelnest.lit",
            "username": "julian_ink",
            "password": "StrongPassword123!",
            "display_name": "Julian Blackwood",
        },
    )
    token = reg_res.json()["access_token"]
    dash = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert dash.status_code == 200
    data = dash.json()
    assert "Julian Blackwood" in data["welcome_heading"]
    assert data["daily_prompt"]["prompt_text"]
    assert data["stats"]["novels_written"] == 0
    assert len(data["ai_suggestions"]) >= 1


def test_admin_rbac_protection(client: TestClient, db_session: Session):
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@novelnest.lit",
            "username": "reader_one",
            "password": "StrongPassword123!",
            "display_name": "Reader One",
        },
    )
    user_token = reg_res.json()["access_token"]
    forbidden = client.get(
        "/api/v1/admin/overview",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert forbidden.status_code == 403

    admin = User(
        email="curator@novelnest.lit",
        username="curator_admin",
        password_hash=hash_password("AdminPass123!"),
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    db_session.add(UserProfile(user=admin, display_name="Chief Curator"))
    db_session.commit()

    login_admin = client.post(
        "/api/v1/auth/login",
        json={"identifier": "curator_admin", "password": "AdminPass123!"},
    )
    admin_token = login_admin.json()["access_token"]
    allowed = client.get(
        "/api/v1/admin/overview",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["total_users"] == 2


def test_canonical_immutability_and_ownership_guards():
    author_id = uuid.uuid4()
    other_user_id = uuid.uuid4()

    # Non-owner is blocked
    with pytest.raises(HTTPException) as exc_owner:
        assert_owner_and_mutable(owner_id=author_id, actor_id=other_user_id)
    assert exc_owner.value.status_code == 403

    # Even the owner cannot mutate a locked canonical published edition
    with pytest.raises(HTTPException) as exc_canon:
        assert_owner_and_mutable(
            owner_id=author_id,
            actor_id=author_id,
            is_locked=True,
            content_category=ContentCategory.CANONICAL,
            publication_state=PublicationState.PUBLISHED_CANONICAL,
        )
    assert exc_canon.value.status_code == 409

    # AI service refuses to target CANONICAL content directly
    ai = GeminiService()
    with pytest.raises(ValueError):
        ai.generate_text(
            prompt="Rewrite ending",
            system_instruction="Test",
            target_category=ContentCategory.CANONICAL,
        )
