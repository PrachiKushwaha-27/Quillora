"""NovelNest FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import init_db
from app.core.rate_limit import limiter

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database schema on startup."""
    init_db()
    yield


def create_app() -> FastAPI:
    """Construct and configure the NovelNest FastAPI application."""
    application = FastAPI(
        title="NovelNest API",
        description=(
            "AI-Powered Literary Universe combining a Writer's Studio, "
            "Characterverse, World Builder, Reader's Corner, and Publishing Community."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )

    application.state.limiter = limiter
    application.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    application.add_middleware(SlowAPIMiddleware)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(api_router, prefix=settings.api_v1_prefix)

    @application.get("/", tags=["Root"])
    def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "tagline": "Where imagination becomes a universe.",
            "docs": "/docs",
        }

    return application


app = create_app()
