"""Budget planning API — set budget, track progress, get alerts."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Budget, Subscription

router = APIRouter(prefix="/budget", tags=["budget"])


class BudgetOut(BaseModel):
    id: str
    monthly_limit: float
    category: str
    alert_threshold_pct: int
    is_active: bool

    model_config = {"from_attributes": True}


class BudgetCreate(BaseModel):
    monthly_limit: float = Field(..., ge=0)
    category: str = "all"
    alert_threshold_pct: int = Field(default=80, ge=0, le=100)
    model_config = {"extra": "forbid"}


class BudgetStatus(BaseModel):
    budget: BudgetOut | None = None
    current_spending: float
    remaining: float
    percent_used: float
    status: str  # safe, warning, exceeded
    breakdown: list[dict]
    forecast: dict


@router.get("/", response_model=list[BudgetOut])
async def list_budgets(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Budget).where(Budget.user_id == user.id, Budget.is_active == True)
    )
    return result.scalars().all()


@router.post("/", response_model=BudgetOut, status_code=201)
async def create_budget(data: BudgetCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    existing = (await db.execute(
        select(Budget).where(Budget.user_id == user.id, Budget.category == data.category, Budget.is_active == True)
    )).scalars().first()
    if existing:
        existing.monthly_limit = data.monthly_limit
        existing.alert_threshold_pct = data.alert_threshold_pct
        await db.commit()
        return existing

    budget = Budget(user_id=user.id, **data.model_dump())
    db.add(budget)
    await db.commit()
    await db.refresh(budget)
    return budget


@router.put("/{budget_id}", response_model=BudgetOut)
async def update_budget(budget_id: str, data: BudgetCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    budget = (await db.execute(select(Budget).where(Budget.id == budget_id, Budget.user_id == user.id))).scalars().first()
    if not budget:
        raise HTTPException(status_code=404, detail="预算不存在")
    budget.monthly_limit = data.monthly_limit
    budget.alert_threshold_pct = data.alert_threshold_pct
    await db.commit()
    return budget


@router.delete("/{budget_id}")
async def delete_budget(budget_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    budget = (await db.execute(select(Budget).where(Budget.id == budget_id, Budget.user_id == user.id))).scalars().first()
    if not budget:
        raise HTTPException(status_code=404)
    budget.is_active = False
    await db.commit()
    return {"ok": True}


@router.get("/status", response_model=BudgetStatus)
async def budget_status(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get current budget status vs actual spending."""
    budgets = (await db.execute(
        select(Budget).where(Budget.user_id == user.id, Budget.is_active == True)
    )).scalars().all()

    subs = (await db.execute(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.status == "active")
    )).scalars().all()

    # Calculate current monthly spending
    monthly_total = sum(s.amount if s.billing_cycle == "monthly" else s.amount / 12 for s in subs)

    # Breakdown by category
    from app.api.analytics import _categorize_subscription
    from collections import defaultdict
    by_cat = defaultdict(float)
    for s in subs:
        cat = _categorize_subscription(s.merchant_name)
        monthly = s.amount if s.billing_cycle == "monthly" else s.amount / 12
        by_cat[cat] += monthly

    breakdown = [{"category": k, "amount": round(v, 2)} for k, v in sorted(by_cat.items(), key=lambda x: x[1], reverse=True)]

    # Primary budget (category=all)
    primary = next((b for b in budgets if b.category == "all"), None)

    if primary:
        remaining = primary.monthly_limit - monthly_total
        pct = round(monthly_total / primary.monthly_limit * 100, 1) if primary.monthly_limit > 0 else 0
        status = "safe" if pct < primary.alert_threshold_pct else "warning" if pct < 100 else "exceeded"
    else:
        primary = None
        remaining = 0
        pct = 0
        status = "no_budget"

    return BudgetStatus(
        budget=primary,
        current_spending=round(monthly_total, 2),
        remaining=round(remaining, 2),
        percent_used=pct,
        status=status,
        breakdown=breakdown,
        forecast={"next_month": round(monthly_total, 2), "yearly": round(monthly_total * 12, 2)},
    )
