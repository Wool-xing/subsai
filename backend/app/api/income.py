from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import IncomeRecord, IncomeConnection, User
from app.services.income_classifier import classify_income, analyze_income_patterns, forecast_income
from app.services.freelancer_tools import detect_income_anomalies

router = APIRouter(prefix="/income", tags=["income"])

class PlatformSync(BaseModel):
    platform: str
    transactions: list[dict]

@router.post("/sync")
async def sync_income(data: PlatformSync, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    saved = 0
    for tx in data.transactions:
        record = IncomeRecord(
            user_id=user.id, source_platform=data.platform,
            amount=float(tx.get("amount", 0)), currency=tx.get("currency", "CNY"),
            amount_cny=float(tx.get("amount_cny", tx.get("amount", 0))),
            category=tx.get("category", "project"),
            transaction_at=datetime.fromisoformat(tx["date"]) if isinstance(tx.get("date"), str) else tx.get("date", datetime.now(timezone.utc)),
            description=tx.get("description", ""), is_confirmed=tx.get("is_confirmed", False),
        )
        db.add(record); saved += 1

    conn = (await db.execute(select(IncomeConnection).where(
        IncomeConnection.user_id == user.id, IncomeConnection.platform == data.platform))).scalars().first()
    if conn: conn.last_synced_at = datetime.now(timezone.utc)
    else:
        db.add(IncomeConnection(user_id=user.id, platform=data.platform, last_synced_at=datetime.now(timezone.utc), status="active"))
    await db.commit()
    return {"synced": saved}

@router.get("/dashboard")
async def income_dashboard(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    records = (await db.execute(
        select(IncomeRecord).where(IncomeRecord.user_id == user.id).order_by(IncomeRecord.transaction_at.desc()).limit(200)
    )).scalars().all()

    monthly = {}
    by_platform = {}
    total = 0.0
    for r in records:
        key = r.transaction_at.strftime("%Y-%m")
        monthly[key] = monthly.get(key, 0) + (r.amount_cny or r.amount)
        by_platform[r.source_platform] = by_platform.get(r.source_platform, 0) + (r.amount_cny or r.amount)
        total += (r.amount_cny or r.amount)

    return {
        "monthly_total": round(total, 2) if records else 0,
        "monthly_trend": dict(sorted(monthly.items())[-12:]),
        "platform_breakdown": by_platform,
        "recent_transactions": records[:20],
    }

@router.get("/connections")
async def list_connections(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(IncomeConnection).where(IncomeConnection.user_id == user.id).order_by(IncomeConnection.last_synced_at.desc()).limit(50)
    )
    return result.scalars().all()


@router.get("/analytics")
async def income_analytics(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """AI-powered income pattern analysis."""
    records = (await db.execute(
        select(IncomeRecord).where(IncomeRecord.user_id == user.id).order_by(IncomeRecord.transaction_at.desc()).limit(500)
    )).scalars().all()
    record_dicts = [{"amount": r.amount_cny or r.amount, "source_platform": r.source_platform, "category": r.category, "transaction_at": str(r.transaction_at), "description": r.description or ""} for r in records]
    analysis = analyze_income_patterns(record_dicts)
    return analysis


@router.get("/forecast")
async def income_forecast(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Forecast next 3 months income."""
    records = (await db.execute(
        select(IncomeRecord).where(IncomeRecord.user_id == user.id).order_by(IncomeRecord.transaction_at.desc()).limit(500)
    )).scalars().all()
    record_dicts = [{"amount": r.amount_cny or r.amount, "transaction_at": str(r.transaction_at)} for r in records]
    return forecast_income(record_dicts, months_ahead=3)


@router.get("/classify")
async def classify_transaction(description: str, amount: float, platform: str = "other"):
    """Classify a single income transaction."""
    return classify_income(description, amount, platform)


@router.get("/anomalies")
async def income_anomalies(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Detect income anomalies — unusual spikes, drops, missing payments."""
    records = (await db.execute(
        select(IncomeRecord).where(IncomeRecord.user_id == user.id).order_by(IncomeRecord.transaction_at.asc()).limit(500)
    )).scalars().all()
    record_dicts = [{"amount": r.amount_cny or r.amount, "source_platform": r.source_platform, "transaction_at": str(r.transaction_at)} for r in records]
    return detect_income_anomalies(record_dicts)
