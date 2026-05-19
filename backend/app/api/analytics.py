"""Analytics API — spending trends, category breakdown, forecasts, health score."""
from datetime import date, datetime, timedelta
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Subscription, BillingHistory, OptimizationSuggestion, Alert

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
async def analytics_overview(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """High-level analytics summary."""
    subs = (await db.execute(
        select(Subscription).where(Subscription.user_id == user.id)
    )).scalars().all()

    active = [s for s in subs if s.status == "active"]
    inactive = [s for s in subs if s.status != "active"]
    monthly_total = sum(s.amount if s.billing_cycle == "monthly" else s.amount / 12 for s in active)
    yearly_total = sum(s.amount if s.billing_cycle == "yearly" else s.amount * 12 for s in active)

    # Alerts count
    unread_alerts = (await db.execute(
        select(func.count(Alert.id)).where(Alert.user_id == user.id, Alert.is_read == False)
    )).scalar() or 0

    # Optimization suggestions
    active_suggestions = (await db.execute(
        select(func.count(OptimizationSuggestion.id)).where(
            OptimizationSuggestion.user_id == user.id,
            OptimizationSuggestion.is_dismissed == False,
        )
    )).scalar() or 0
    potential_savings = (await db.execute(
        select(func.coalesce(func.sum(OptimizationSuggestion.potential_savings), 0)).where(
            OptimizationSuggestion.user_id == user.id,
            OptimizationSuggestion.is_dismissed == False,
        )
    )).scalar() or 0

    return {
        "total_subscriptions": len(subs),
        "active_subscriptions": len(active),
        "inactive_subscriptions": len(inactive),
        "monthly_spend": round(monthly_total, 2),
        "yearly_spend": round(yearly_total, 2),
        "unread_alerts": unread_alerts,
        "optimization_count": active_suggestions,
        "potential_savings": round(potential_savings, 2),
        "health_score": _calculate_health_score(active, monthly_total),
    }


@router.get("/trends")
async def spending_trends(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Monthly spending trends for last 12 months."""
    today = date.today()
    start = date(today.year - 1, today.month, 1)

    bills = (await db.execute(
        select(BillingHistory).join(Subscription).where(
            Subscription.user_id == user.id,
            BillingHistory.billed_at >= start,
        ).order_by(BillingHistory.billed_at.asc())
    )).scalars().all()

    monthly = defaultdict(float)
    for b in bills:
        key = b.billed_at.strftime("%Y-%m")
        monthly[key] += b.amount

    months = []
    cursor = start
    while cursor <= today:
        key = cursor.strftime("%Y-%m")
        months.append({"month": key, "amount": round(monthly.get(key, 0), 2)})
        if cursor.month == 12:
            cursor = date(cursor.year + 1, 1, 1)
        else:
            cursor = date(cursor.year, cursor.month + 1, 1)

    # Trend direction and percentage change
    recent = [m["amount"] for m in months[-3:] if m["amount"] > 0]
    trend = "stable"
    if len(recent) >= 2:
        if recent[-1] > recent[0] * 1.1:
            trend = "rising"
        elif recent[-1] < recent[0] * 0.9:
            trend = "falling"

    return {
        "months": months,
        "total_12m": round(sum(m["amount"] for m in months), 2),
        "monthly_average": round(sum(m["amount"] for m in months) / 12, 2),
        "trend": trend,
    }


@router.get("/categories")
async def category_breakdown(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Spending by category."""
    subs = (await db.execute(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.status == "active")
    )).scalars().all()

    categories = defaultdict(lambda: {"total": 0, "count": 0, "subscriptions": []})
    for s in subs:
        cat = _categorize_subscription(s.merchant_name)
        monthly = s.amount if s.billing_cycle == "monthly" else s.amount / 12
        categories[cat]["total"] += monthly
        categories[cat]["count"] += 1
        categories[cat]["subscriptions"].append({
            "name": s.merchant_name,
            "amount": s.amount,
            "billing_cycle": s.billing_cycle,
        })

    return {
        "categories": [
            {"name": k, "total": round(v["total"], 2), "count": v["count"], "subscriptions": v["subscriptions"]}
            for k, v in sorted(categories.items(), key=lambda x: x[1]["total"], reverse=True)
        ],
        "total_monthly": round(sum(v["total"] for v in categories.values()), 2),
    }


@router.get("/forecast")
async def spending_forecast(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Forecast next month's spending based on active subscriptions and trends."""
    subs = (await db.execute(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.status == "active")
    )).scalars().all()

    monthly_committed = 0
    yearly_monthly = 0
    variable_estimate = 0

    for s in subs:
        if s.billing_cycle == "monthly":
            monthly_committed += s.amount
        elif s.billing_cycle == "yearly":
            yearly_monthly += s.amount / 12
        elif s.billing_cycle == "weekly":
            monthly_committed += s.amount * 4.33
        elif s.billing_cycle == "quarterly":
            monthly_committed += s.amount / 3

    committed = monthly_committed + yearly_monthly

    # Upcoming bills
    today = date.today()
    next_30_days = []
    for s in subs:
        if s.next_billing_date and s.next_billing_date <= today + timedelta(days=30):
            next_30_days.append({
                "name": s.merchant_name,
                "amount": s.amount,
                "date": str(s.next_billing_date),
            })

    next_30_days.sort(key=lambda x: x["date"])

    return {
        "forecast_monthly": round(committed, 2),
        "committed_monthly": round(monthly_committed, 2),
        "committed_yearly_monthly": round(yearly_monthly, 2),
        "upcoming_30_days": next_30_days,
        "upcoming_total_30d": round(sum(b["amount"] for b in next_30_days), 2),
    }


@router.get("/health")
async def subscription_health(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Subscription health score with breakdown."""
    subs = (await db.execute(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.status == "active")
    )).scalars().all()

    if not subs:
        return {"score": 100, "status": "excellent", "findings": [], "recommendations": []}

    monthly_total = sum(s.amount if s.billing_cycle == "monthly" else s.amount / 12 for s in subs)
    findings = []
    recommendations = []

    # Check duplicates
    names_lower = [s.merchant_name.lower() for s in subs]
    for i, name in enumerate(names_lower):
        similar = [names_lower[j] for j in range(len(names_lower)) if i != j and _is_similar(name, names_lower[j])]
        if similar:
            findings.append(f"可能重复订阅: {subs[i].merchant_name} 与 {', '.join(similar)}")
            recommendations.append(f"检查 {subs[i].merchant_name} 是否有替代方案，考虑取消多余订阅")
            break

    # Check high-cost
    high_cost = [s for s in subs if s.amount > monthly_total * 0.3]
    for s in high_cost:
        findings.append(f"高成本订阅: {s.merchant_name} ¥{s.amount}/月，占总支出 {round(s.amount/monthly_total*100)}%")

    # Check yearly vs monthly optimization
    for s in subs:
        if s.billing_cycle == "monthly" and s.amount > 10:
            yearly_estimate = s.amount * 12 * 0.8  # typical 20% discount for yearly
            recommendations.append(f"{s.merchant_name}: 月付 ¥{s.amount}×12=¥{s.amount*12:.0f}/年，年付约省 ¥{round(s.amount*12*0.2)}")

    # Check low-usage indicators
    for s in subs:
        if s.confidence < 0.5:
            findings.append(f"低置信度订阅: {s.merchant_name}（交易模式不规律，可能非重复订阅）")

    # Calculate score
    score = _calculate_health_score(subs, monthly_total)
    status = "excellent" if score >= 80 else "good" if score >= 60 else "fair" if score >= 40 else "poor"

    return {
        "score": score,
        "status": status,
        "monthly_total": round(monthly_total, 2),
        "active_count": len(subs),
        "findings": findings[:8],
        "recommendations": recommendations[:5],
    }


def _calculate_health_score(active_subs: list[Subscription], monthly_total: float) -> int:
    """Calculate subscription health score (0-100)."""
    if not active_subs:
        return 100
    score = 100
    # Too many subscriptions
    if len(active_subs) > 8:
        score -= (len(active_subs) - 8) * 5
    # High monthly spend (arbitrary threshold)
    if monthly_total > 500:
        score -= min(20, int((monthly_total - 500) / 50))
    # Low-confidence subscriptions
    low_conf = sum(1 for s in active_subs if s.confidence < 0.5)
    score -= low_conf * 5
    # Penalty for no yearly billing (all monthly)
    if all(s.billing_cycle == "monthly" for s in active_subs) and len(active_subs) > 2:
        score -= 10
    return max(0, min(100, score))


def _categorize_subscription(name: str) -> str:
    """Categorize subscription by merchant name."""
    name_lower = name.lower()
    categories = {
        "视频娱乐": ["netflix", "youtube", "bilibili", "iqiyi", "youku", "腾讯视频", "爱奇艺", "优酷", "芒果", "disney", "hbo", "hulu", "prime video"],
        "音乐音频": ["spotify", "apple music", "网易云", "qq音乐", "喜马拉雅", "蜻蜓", " audible"],
        "云存储": ["icloud", "google one", "dropbox", "百度网盘", "阿里云盘", "onedrive"],
        "办公效率": ["microsoft 365", "notion", "chatgpt", "eversign", "adobe", "canva", "figma", "wps", "飞书", "钉钉"],
        "阅读学习": ["kindle", "得到", "知乎", "樊登", "coursera", "duolingo", "微信读书"],
        "游戏": ["steam", "xbox", "playstation", "nintendo", "原神", "王者"],
        "健身健康": ["keep", "peloton", "fitbit", "calm", "headspace"],
        "外卖快递": ["美团", "饿了么", "叮咚", "盒马"],
    }
    for cat, keywords in categories.items():
        if any(kw in name_lower for kw in keywords):
            return cat
    return "其他"


def _is_similar(a: str, b: str) -> bool:
    """Check if two names are similar (simple overlap)."""
    if a == b:
        return True
    # Check if one contains the other
    if a in b or b in a:
        return True
    # Word overlap
    a_words = set(a.split())
    b_words = set(b.split())
    if not a_words or not b_words:
        return False
    overlap = len(a_words & b_words) / min(len(a_words), len(b_words))
    return overlap > 0.5
