import json
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import BillConnection, Subscription, BillingHistory, User, OptimizationSuggestion, Alert
from app.services.bill_parser import parse_transactions
from app.services.subscription_detector import detect_subscriptions
from app.services.ai_bill_parser import parse_bill_with_ai, analyze_bill_patterns

router = APIRouter(prefix="/bills", tags=["bills"])


@router.get("/connections")
async def list_connections(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(BillConnection).where(BillConnection.user_id == user.id)
    )
    return result.scalars().all()


@router.post("/import")
async def import_bill(
    source_type: str = Form(...),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if source_type not in ("alipay", "wechat", "bank"):
        raise HTTPException(status_code=400, detail="Unsupported source type")

    content = (await file.read()).decode("utf-8", errors="replace")
    transactions = parse_transactions(source_type, content)

    # Run AI analysis on transactions for better categorization
    analysis = await analyze_bill_patterns(transactions)

    # Save/update connection
    conn = (await db.execute(
        select(BillConnection).where(
            BillConnection.user_id == user.id,
            BillConnection.source_type == source_type,
        )
    )).scalars().first()

    from datetime import datetime
    if conn:
        conn.last_synced_at = datetime.now(timezone.utc)
    else:
        conn = BillConnection(
            user_id=user.id,
            source_type=source_type,
            last_synced_at=datetime.now(timezone.utc),
        )
        db.add(conn)

    # Detect subscriptions
    detected = detect_subscriptions(transactions)

    saved_subs = []
    for d in detected:
        if d["confidence"] < 0.5:
            continue
        next_date = date.fromisoformat(d["next_billing_date"]) if d.get("next_billing_date") else None
        sub = Subscription(
            user_id=user.id,
            merchant_name=d["merchant_name"],
            amount=round(d["amount"], 2),
            billing_cycle=d["billing_cycle"],
            next_billing_date=next_date,
            confidence=d["confidence"],
            payment_method=source_type,
        )
        db.add(sub)
        saved_subs.append(sub)

    await db.commit()

    return {
        "imported_transactions": len(transactions),
        "detected_subscriptions": len(detected),
        "saved_subscriptions": len(saved_subs),
        "subscriptions": [{
            "merchant_name": s.merchant_name,
            "amount": s.amount,
            "billing_cycle": s.billing_cycle,
            "confidence": s.confidence,
        } for s in saved_subs],
        "analysis": analysis,
    }


@router.get("/dashboard")
async def dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get dashboard summary: monthly spend, yearly projection, trend, optimization suggestions."""
    from sqlalchemy import func
    from datetime import timedelta

    subs = (await db.execute(
        select(Subscription).where(
            Subscription.user_id == user.id,
            Subscription.status == "active",
        )
    )).scalars().all()

    monthly_total = 0.0
    yearly_total = 0.0
    for sub in subs:
        monthly = sub.amount
        if sub.billing_cycle == "yearly":
            monthly = sub.amount / 12
        elif sub.billing_cycle == "weekly":
            monthly = sub.amount * 4.33
        elif sub.billing_cycle == "quarterly":
            monthly = sub.amount / 3
        monthly_total += monthly
        yearly_total += sub.amount * {
            "monthly": 12, "weekly": 52, "yearly": 1, "quarterly": 4,
        }.get(sub.billing_cycle, 12)

    # Billing history trend (last 6 months)
    history = (await db.execute(
        select(BillingHistory).where(
            BillingHistory.subscription_id.in_([s.id for s in subs])
        ).order_by(BillingHistory.billed_at.asc())
    )).scalars().all()

    monthly_trend = {}
    for h in history:
        key = h.billed_at.strftime("%Y-%m")
        monthly_trend[key] = monthly_trend.get(key, 0) + h.amount

    # Next month estimate (simple: same as this month unless yearly bills due)
    from datetime import date as date_type
    today = date_type.today()
    next_month_extra = 0.0
    for sub in subs:
        if sub.billing_cycle == "yearly" and sub.next_billing_date:
            days_until = (sub.next_billing_date - today).days
            if 0 <= days_until <= 30:
                next_month_extra += sub.amount
    next_month_estimate = round(monthly_total + next_month_extra, 2)

    # Potential savings from non-dismissed optimization suggestions
    optimizations = (await db.execute(
        select(OptimizationSuggestion).where(
            OptimizationSuggestion.user_id == user.id,
            OptimizationSuggestion.is_dismissed == False,
        ).limit(5)
    )).scalars().all()

    # Recent alerts count
    alert_count = (await db.execute(
        select(func.count(Alert.id)).where(
            Alert.user_id == user.id,
            Alert.is_read == False,
        )
    )).scalar() or 0

    return {
        "active_subscriptions": len(subs),
        "monthly_spend": round(monthly_total, 2),
        "yearly_projection": round(yearly_total, 2),
        "next_month_estimate": next_month_estimate,
        "monthly_trend": monthly_trend,
        "subscriptions": subs,
        "optimizations": optimizations,
        "unread_alerts": alert_count,
        "potential_savings": round(sum(o.potential_savings for o in optimizations), 2),
    }


class ParseTextRequest(BaseModel):
    content: str
    source_type: str = "text"  # text, email, sms
    model_config = {"extra": "forbid"}


@router.post("/parse-text")
async def parse_text_bill(
    req: ParseTextRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Parse free-text bill content (email body, SMS, manual paste) to detect subscriptions."""
    content = req.content.strip()
    if len(content) < 10:
        raise HTTPException(status_code=400, detail="Content too short")

    # Convert text lines to transaction-like records
    from app.services.ai_client import chat
    prompt = f"""从以下文本中提取所有订阅类支出记录。
文本内容：
{content[:3000]}

返回JSON数组: [{{"merchant_name":"服务名","amount":金额,"billing_cycle":"monthly|yearly|weekly|quarterly","confidence":0.0-1.0,"next_billing_date":"YYYY-MM-DD或null"}}]
只返回JSON数组，如果没找到订阅返回空数组[]。"""

    ai_result = chat(prompt, system="你是账单解析专家，从文本中提取订阅信息。只返回JSON。")
    detected = []
    if ai_result:
        try:
            raw = ai_result.strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1].rsplit("\n```", 1)[0]
            detected = json.loads(raw)
        except json.JSONDecodeError:
            detected = []

    saved_subs = []
    for d in detected:
        if not isinstance(d, dict) or d.get("confidence", 0) < 0.4:
            continue
        next_date = date.fromisoformat(d["next_billing_date"]) if d.get("next_billing_date") else None
        sub = Subscription(
            user_id=user.id,
            merchant_name=d.get("merchant_name", "Unknown"),
            amount=round(float(d.get("amount", 0)), 2),
            billing_cycle=d.get("billing_cycle", "monthly"),
            next_billing_date=next_date,
            confidence=d.get("confidence", 0.5),
            payment_method=req.source_type,
        )
        db.add(sub)
        saved_subs.append(sub)

    await db.commit()

    return {
        "detected_count": len(detected),
        "saved_count": len(saved_subs),
        "subscriptions": [{"merchant_name": s.merchant_name, "amount": s.amount, "confidence": s.confidence} for s in saved_subs],
    }
