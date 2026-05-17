from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models import User, Subscription, BillingHistory, OptimizationSuggestion, Alert

router = APIRouter(prefix="/auth", tags=["auth"])

DEMO_SUBS = [
    {"merchant_name": "Netflix", "amount": 15.99, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Spotify", "amount": 9.99, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "iCloud+ 200GB", "amount": 21.00, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "ChatGPT Plus", "amount": 20.00, "billing_cycle": "monthly", "status": "active"},
    {"merchant_name": "Amazon Prime", "amount": 288.00, "billing_cycle": "yearly", "status": "active"},
]

DEMO_OPTIMIZATIONS = [
    {"title": "换年付省25%", "content": "Spotify 月付¥9.99，年付仅需¥89（相当于¥7.42/月），每年省¥30。", "potential_savings": 30.0, "suggestion_type": "downgrade"},
    {"title": "检查iCloud容量", "content": "iCloud+ 200GB月付¥21，实测只用80GB，降级50GB套餐（¥6/月）每年省¥180。", "potential_savings": 180.0, "suggestion_type": "downgrade"},
    {"title": "共享家庭方案", "content": "Netflix ¥15.99 + Spotify ¥9.99 + ChatGPT Plus ¥20，部分服务支持家庭共享可省50%。", "potential_savings": 23.0, "suggestion_type": "optimize"},
]


async def seed_demo_data(user_id: str, db: AsyncSession):
    """Create rich demo subscriptions with 6 months of billing history."""
    today = date.today()
    subs = []
    for sd in DEMO_SUBS:
        sub = Subscription(
            user_id=user_id,
            merchant_name=sd["merchant_name"],
            amount=sd["amount"],
            billing_cycle=sd["billing_cycle"],
            status=sd["status"],
            next_billing_date=today + timedelta(days={"monthly": 30, "yearly": 365}.get(sd["billing_cycle"], 30)),
        )
        db.add(sub)
        subs.append(sub)
    await db.flush()

    for sub in subs:
        monthly_amount = sub.amount if sub.billing_cycle == "monthly" else sub.amount / 12
        for month_offset in range(6, 0, -1):
            billed_date = today - timedelta(days=30 * month_offset)
            variation = 0.95 + 0.1 * (hash(sub.merchant_name + str(month_offset)) % 100) / 100
            db.add(BillingHistory(
                subscription_id=sub.id,
                amount=round(monthly_amount * variation, 2),
                billed_at=datetime(billed_date.year, billed_date.month, 15),
            ))

    now = datetime.now(timezone.utc)
    for i, od in enumerate(DEMO_OPTIMIZATIONS):
        db.add(OptimizationSuggestion(
            user_id=user_id,
            subscription_id=subs[i % len(subs)].id,
            suggestion_type=od["suggestion_type"],
            title=od["title"],
            description=od["content"],
            potential_savings=od["potential_savings"],
        ))

    db.add(Alert(user_id=user_id, subscription_id=subs[0].id, alert_type="trial_ending",
                  title="Netflix 试用即将到期", body="试用将在3天后到期，届时将扣款¥15.99。"))
    db.add(Alert(user_id=user_id, subscription_id=subs[3].id, alert_type="price_increase",
                  title="ChatGPT Plus 涨价提醒", body="ChatGPT Plus 下月起调整为¥25/月。"))

    await db.flush()


async def ensure_demo_user(db: AsyncSession):
    """Create demo user at startup if not exists."""
    existing = (await db.execute(select(User).where(User.phone == "13800000000"))).scalars().first()
    if existing:
        return
    user = User(phone="13800000000", hashed_password=hash_password("demo123"))
    db.add(user)
    await db.flush()
    await db.commit()
    await seed_demo_data(user.id, db)
    await db.commit()


class RegisterRequest(BaseModel):
    phone: str
    password: str


class LoginRequest(BaseModel):
    phone: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    user_id: str
    phone: str


@router.post("/register", response_model=AuthResponse)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = (await db.execute(select(User).where(User.phone == req.phone))).scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="Phone already registered")

    user = User(phone=req.phone, hashed_password=hash_password(req.password))
    db.add(user)
    await db.flush()
    await seed_demo_data(user.id, db)
    await db.commit()
    await db.refresh(user)

    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user_id=user.id, phone=user.phone)


@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.phone == req.phone))).scalars().first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user_id=user.id, phone=user.phone)
