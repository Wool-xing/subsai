from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import Alert, User
from app.services.alert_service import generate_alerts

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/")
async def list_alerts(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    alerts = await generate_alerts(db, user.id)
    existing = (await db.execute(
        select(Alert).where(Alert.user_id == user.id).order_by(Alert.created_at.desc()).limit(50)
    )).scalars().all()
    return existing


@router.put("/{alert_id}/read")
async def mark_read(
    alert_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    alert = (await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == user.id)
    )).scalars().first()
    if alert:
        alert.is_read = True
        await db.commit()
    return {"detail": "ok"}
