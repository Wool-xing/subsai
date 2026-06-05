"""Push token registration API."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import PushToken, User

router = APIRouter(prefix="/push", tags=["push"])


class RegisterPushRequest(BaseModel):
    token: str
    platform: str = "expo"  # expo, fcm, apns
    model_config = {"extra": "forbid"}


@router.post("/register")
async def register_push_token(
    req: RegisterPushRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Register a device push token for the current user."""
    existing = (await db.execute(
        select(PushToken).where(PushToken.token == req.token)
    )).scalars().first()

    if existing:
        if existing.user_id != user.id:
            raise HTTPException(status_code=409, detail="Token belongs to another account")
        existing.is_active = True
        await db.commit()
        return {"detail": "updated"}

    pt = PushToken(
        user_id=user.id,
        token=req.token,
        platform=req.platform,
    )
    db.add(pt)
    await db.commit()
    return {"detail": "registered"}


@router.post("/unregister")
async def unregister_push_token(
    req: RegisterPushRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Unregister a device push token."""
    result = await db.execute(
        select(PushToken).where(
            PushToken.token == req.token,
            PushToken.user_id == user.id,
        )
    )
    pt = result.scalars().first()
    if pt:
        pt.is_active = False
        await db.commit()
    return {"detail": "ok"}
