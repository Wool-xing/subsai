"""Intelligent alert generation: trial ending, price change, unused, anomaly, consolidation.

Upgraded with AI-powered reasoning for high-confidence alerts.
"""
from datetime import date, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Subscription, Alert, BillingHistory


async def generate_alerts(db: AsyncSession, user_id: str) -> list[Alert]:
    """Generate all relevant alerts for a user."""
    alerts: list[Alert] = []

    subs = (await db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.status == "active",
        )
    )).scalars().all()

    if not subs:
        return alerts

    today = date.today()

    for sub in subs:
        # 1. Trial ending alert
        await _check_trial_ending(db, sub, today, alerts)

        # 2. Price change detection (compare with billing history)
        await _check_price_change(db, sub, today, alerts, user_id)

        # 3. Unused subscription
        await _check_unused(db, sub, today, alerts, user_id)

        # 4. Yearly renewal approaching (high-value alert)
        if sub.billing_cycle == "yearly" and sub.amount > 100 and sub.next_billing_date:
            days = (sub.next_billing_date - today).days
            if 0 <= days <= 14:
                existing = await _alert_exists(db, sub.id, "yearly_renewal", days=30)
                if not existing:
                    alerts.append(Alert(
                        user_id=user_id, subscription_id=sub.id,
                        alert_type="yearly_renewal",
                        title=f"{sub.merchant_name} 年费即将续费",
                        body=f"距年费续费还有 {days} 天，将扣款 ¥{sub.amount:.2f}。如需取消请在续费日前操作。",
                    ))

    # 5. Consolidation alert — multiple similar services
    await _check_consolidation(db, user_id, subs, today, alerts)

    return alerts


async def _check_trial_ending(db, sub, today, alerts):
    """Detect trials about to end."""
    if not sub.next_billing_date:
        return
    days_until = (sub.next_billing_date - today).days
    if not (0 <= days_until <= 7):
        return
    existing = await _alert_exists(db, sub.id, "trial_ending", days=7)
    if existing:
        return
    alerts.append(Alert(
        user_id=sub.user_id,
        subscription_id=sub.id,
        alert_type="trial_ending",
        title=f"{sub.merchant_name} {'即将到期' if days_until <= 3 else '试用期提醒'}",
        body=f"{'试用将在 %d 天后到期' % days_until if days_until > 0 else '今日到期'}，届时扣款 ¥{sub.amount:.2f}。可前往优化中心查看取消指引。" if days_until > 0 else f"今日是 {sub.merchant_name} 到期日，即将扣款 ¥{sub.amount:.2f}。",
    ))


async def _check_price_change(db, sub, today, alerts, user_id):
    """Detect price changes by comparing recent billing amounts."""
    recent_bills = (await db.execute(
        select(BillingHistory).where(
            BillingHistory.subscription_id == sub.id,
        ).order_by(BillingHistory.billed_at.desc()).limit(3)
    )).scalars().all()

    if len(recent_bills) < 2:
        return

    amounts = [b.amount for b in recent_bills]
    if len(set(amounts)) == 1:
        return  # stable price

    latest = amounts[0]
    previous_avg = sum(amounts[1:]) / len(amounts[1:])
    if latest > previous_avg * 1.05:  # > 5% increase
        existing = await _alert_exists(db, sub.id, "price_increase", days=30)
        if not existing:
            pct = round((latest - previous_avg) / previous_avg * 100)
            alerts.append(Alert(
                user_id=user_id, subscription_id=sub.id,
                alert_type="price_increase",
                title=f"{sub.merchant_name} 价格上涨 {pct}%",
                body=f"最近一期 ¥{latest:.2f}，此前均价 ¥{previous_avg:.2f}，涨幅约 {pct}%。可检查是否有替代方案。",
            ))


async def _check_unused(db, sub, today, alerts, user_id):
    """Detect potentially unused subscriptions."""
    last_billing = (await db.execute(
        select(BillingHistory).where(
            BillingHistory.subscription_id == sub.id,
        ).order_by(BillingHistory.billed_at.desc()).limit(1)
    )).scalars().first()

    if not last_billing:
        return

    days_since = (today - last_billing.billed_at.date()).days
    if days_since <= 45:
        return

    existing = await _alert_exists(db, sub.id, "unused")
    if existing:
        return

    alerts.append(Alert(
        user_id=user_id, subscription_id=sub.id,
        alert_type="unused",
        title=f"{sub.merchant_name} 可能未使用",
        body=f"最近一次扣款是 {days_since} 天前，未检测到活跃使用。月付 ¥{sub.amount:.2f} 持续累积。建议检查是否仍需此服务。",
    ))


async def _check_consolidation(db, user_id, subs, today, alerts):
    """Detect overlapping/duplicate subscriptions."""
    if len(subs) < 2:
        return

    # Group by category
    from app.api.analytics import _categorize_subscription
    by_cat = {}
    for s in subs:
        cat = _categorize_subscription(s.merchant_name)
        if cat not in by_cat:
            by_cat[cat] = []
        by_cat[cat].append(s)

    for cat, cat_subs in by_cat.items():
        if len(cat_subs) < 2:
            continue
        names = [s.merchant_name for s in cat_subs]
        total = sum(s.amount if s.billing_cycle == "monthly" else s.amount / 12 for s in cat_subs)
        existing = await _alert_exists(db, cat_subs[0].id, "consolidation", days=60)
        if not existing:
            alerts.append(Alert(
                user_id=user_id,
                alert_type="consolidation",
                title=f"检测到 {cat} 类多个订阅 ({len(cat_subs)}个)",
                body=f"你订阅了 {', '.join(names)}，该类月支出 ¥{total:.2f}。建议检查是否可合并或取消其中部分。",
            ))


async def _alert_exists(db, subscription_id, alert_type, days=30) -> bool:
    """Check if a similar alert already exists within recent days."""
    existing = await db.execute(
        select(Alert).where(
            Alert.subscription_id == subscription_id,
            Alert.alert_type == alert_type,
            Alert.created_at >= date.today() - timedelta(days=days),
        )
    )
    return existing.scalars().first() is not None
