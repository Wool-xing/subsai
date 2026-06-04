from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import Alert, User
from app.services.alert_service import generate_alerts
from app.services.push_service import send_push

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/")
async def list_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    new_alerts = await generate_alerts(db, user.id)
    if new_alerts:
        for a in new_alerts:
            db.add(a)
        await db.commit()
        # Send push for new alerts
        for a in new_alerts:
            await send_push(db, user.id, a.title, a.body)

    base_q = select(Alert).where(Alert.user_id == user.id)
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    result = await db.execute(
        base_q.order_by(Alert.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    return {"items": result.scalars().all(), "total": total, "page": page, "page_size": page_size}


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
