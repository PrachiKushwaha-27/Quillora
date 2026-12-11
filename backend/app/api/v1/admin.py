"""Administrator-only moderation and platform activity endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.community import ContentReport
from app.models.enums import PublicationState, ReportStatus, UserRole
from app.models.novel import Novel
from app.models.user import User

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get(
    "/overview",
    summary="Platform moderation overview (Administrator role required)",
)
def get_admin_overview(
    _admin: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
    total_users = db.scalar(select(func.count(User.id))) or 0
    published_novels = db.scalar(
        select(func.count(Novel.id)).where(
            Novel.publication_state == PublicationState.PUBLISHED_CANONICAL
        )
    ) or 0
    open_reports = db.scalar(
        select(func.count(ContentReport.id)).where(
            ContentReport.status == ReportStatus.OPEN
        )
    ) or 0

    return {
        "total_users": int(total_users),
        "published_novels": int(published_novels),
        "open_reports": int(open_reports),
    }
