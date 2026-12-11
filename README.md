<<<<<<< HEAD
# NovelNest — An AI-Powered Literary Universe

> **“Where imagination becomes a universe.”**  
> *Every story has a world. Every world has a story.*

NovelNest combines a professional AI novel-writing studio, an immutable canonical digital library, spoiler-aware character interactions, world-building tools with RAG-backed Story Memory, and a literary publishing community.

---

## Core Architecture & Story Integrity

NovelNest enforces a strict three-tier separation across database models, API guards, AI prompts, and UI badges:

1. **`CANONICAL` (Published Editions)**
   - Once an author finalizes and publishes a novel edition (`NovelEdition.is_locked = True`), its chapters and ending are permanently immutable.
   - Readers, community comments, reviews, and AI services cannot alter published canonical content.
   - Authors who wish to revise a published work create a new draft edition while preserving earlier published editions intact.
2. **`DRAFT` (Author-Controlled Manuscripts)**
   - Private works-in-progress owned strictly by the author (`assert_owner_and_mutable`).
   - AI assistance in Writer's Studio generates editable suggestions that never automatically overwrite the author's prose.
3. **`NON-CANONICAL` (Hypotheticals, What-Ifs & Character Chat)**
   - AI-generated hypothetical scenarios, alternative endings, and character roleplay are stored separately and explicitly labeled as non-canonical experiments.

---

## Project Structure

```text
Quillora/
├── .env.example                 # Environment variable template (no hardcoded secrets)
├── docker-compose.yml           # PostgreSQL 16 + pgvector local database service
├── README.md
├── backend/
│   ├── alembic.ini              # Alembic database migration configuration
│   ├── alembic/                 # Migration environment & version scripts
│   ├── db/
│   │   └── init_pgvector.sql    # Enables pgvector extension on PostgreSQL startup
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py              # FastAPI app factory, CORS, SlowAPI rate limiting
│   │   ├── core/
│   │   │   ├── config.py        # Pydantic Settings (JWT, DB, Gemini, CORS)
│   │   │   ├── database.py      # SQLAlchemy 2.0 engine, GUID & pgvector EmbeddingVector
│   │   │   ├── rate_limit.py    # SlowAPI rate limiter
│   │   │   └── security.py      # Bcrypt hashing, JWT tokens, RBAC, canonical guards
│   │   ├── models/              # Normalized SQLAlchemy ORM schema (32 tables)
│   │   ├── schemas/             # Pydantic v2 request/response contracts
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── dashboard_service.py
│   │   │   └── ai/
│   │   │       └── client.py    # Google Gemini client & non-canonical safety boundary
│   │   └── api/v1/
│   │       ├── health.py
│   │       ├── auth.py
│   │       ├── dashboard.py
│   │       ├── admin.py
│   │       └── router.py
│   └── tests/
│       └── test_phase1_foundation.py
└── frontend/
    ├── package.json
    ├── tailwind.config.ts       # Dark Academia & Sunlit Parchment design tokens
    ├── vite.config.ts
    └── src/
        ├── context/             # AuthContext (JWT + refresh) & ThemeContext
        ├── services/            # Typed API client with automatic token refresh
        ├── components/          # AppShell (11-link sidebar + mobile drawer), UI primitives
        └── pages/               # LandingPage, AuthPage, DashboardPage, SettingsPage
```

---

## Phase 1 API Documentation

Base URL: `http://localhost:8000/api/v1` (interactive Swagger docs at `/docs`).

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Public | Service health, active DB dialect, and Gemini configuration status |
| `POST` | `/api/v1/auth/register` | Public | Register a unified Reader + Writer account & literary profile |
| `POST` | `/api/v1/auth/login` | Public | Authenticate via email or username and receive JWT access & refresh tokens |
| `POST` | `/api/v1/auth/refresh` | Public | Exchange a valid refresh token for rotated JWT tokens |
| `GET` | `/api/v1/auth/me` | Bearer JWT | Retrieve authenticated user and profile preferences |
| `PATCH` | `/api/v1/auth/profile` | Bearer JWT | Update display name, pen name, bio, persona, theme, and daily word goal |
| `GET` | `/api/v1/dashboard` | Bearer JWT | Personalized dashboard (continue writing/reading, stats, universes, daily prompt) |
| `GET` | `/api/v1/admin/overview` | Admin JWT | Role-protected platform moderation metrics |

---

## Setup & Installation

### 1. Environment Configuration
```bash
cp .env.example .env
```
Update `JWT_SECRET_KEY` (at least 32 random bytes) and `GEMINI_API_KEY` inside `.env`.

### 2. PostgreSQL + pgvector Database
If Docker is available:
```bash
docker compose up -d postgres
```
Alternatively, configure `DATABASE_URL=sqlite:///./novelnest_dev.db` in `.env` for local SQLite development without Docker.

### 3. Backend Setup & Run
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Run backend tests:
```bash
cd backend
.venv/bin/pytest -v
```

### 4. Frontend Setup & Run
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.
=======
# Quillora
AI-powered literary universe for readers and writers.
>>>>>>> fc9afa7900f86f8583f7777fdd4ea59db057d403
