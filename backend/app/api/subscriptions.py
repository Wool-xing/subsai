from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import Subscription, BillingHistory, User

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


class SubscriptionCreate(BaseModel):
    merchant_name: str
    amount: float = Field(..., gt=0)
    currency: str = "CNY"
    billing_cycle: str
    next_billing_date: str | None = None
    payment_method: str | None = None
    confidence: float = Field(default=1.0, ge=0, le=1.0)
    model_config = {"extra": "forbid"}


class SubscriptionUpdate(BaseModel):
    merchant_name: str | None = None
    amount: float | None = Field(default=None, gt=0)
    billing_cycle: str | None = None
    next_billing_date: str | None = None
    status: str | None = None
    model_config = {"extra": "forbid"}


@router.get("/")
async def list_subscriptions(
    status: str | None = None,
    page: int = 1,
    page_size: int = 20,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = select(Subscription).where(Subscription.user_id == user.id)
    if status:
        q = q.where(Subscription.status == status)
    q = q.order_by(Subscription.next_billing_date.asc().nulls_last())
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar() or 0
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    return {"items": result.scalars().all(), "total": total, "page": page, "page_size": page_size}


@router.get("/{sub_id}")
async def get_subscription(
    sub_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    sub = (await db.execute(
        select(Subscription).where(Subscription.id == sub_id, Subscription.user_id == user.id)
    )).scalars().first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    # Include billing history
    history = (await db.execute(
        select(BillingHistory).where(BillingHistory.subscription_id == sub_id).order_by(BillingHistory.billed_at.desc()).limit(12)
    )).scalars().all()

    return {"subscription": sub, "billing_history": history}


@router.post("/")
async def create_subscription(
    data: SubscriptionCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from datetime import date as date_type
    sub = Subscription(
        user_id=user.id,
        merchant_name=data.merchant_name,
        amount=data.amount,
        currency=data.currency,
        billing_cycle=data.billing_cycle,
        next_billing_date=date_type.fromisoformat(data.next_billing_date) if data.next_billing_date else None,
        payment_method=data.payment_method,
        confidence=data.confidence,
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)
    return sub


@router.put("/{sub_id}")
async def update_subscription(
    sub_id: str,
    data: SubscriptionUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    sub = (await db.execute(
        select(Subscription).where(Subscription.id == sub_id, Subscription.user_id == user.id)
    )).scalars().first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    if data.merchant_name is not None:
        sub.merchant_name = data.merchant_name
    if data.amount is not None:
        sub.amount = data.amount
    if data.billing_cycle is not None:
        sub.billing_cycle = data.billing_cycle
    if data.next_billing_date is not None:
        from datetime import date as date_type
        sub.next_billing_date = date_type.fromisoformat(data.next_billing_date)
    if data.status is not None:
        sub.status = data.status

    await db.commit()
    await db.refresh(sub)
    return sub


@router.delete("/{sub_id}")
async def delete_subscription(
    sub_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    sub = (await db.execute(
        select(Subscription).where(Subscription.id == sub_id, Subscription.user_id == user.id)
    )).scalars().first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    sub.status = "cancelled"
    await db.commit()
    return {"detail": "Subscription cancelled"}
