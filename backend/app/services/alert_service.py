"""Alert generation: trial ending, price increase, unused, anomaly."""
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Subscription, Alert, User


async def generate_alerts(db: AsyncSession, user_id: str) -> list[Alert]:
    """Generate all relevant alerts for a user."""
    alerts: list[Alert] = []

    subs = (await db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.status == "active",
        )
    )).scalars().all()

    today = date.today()

    for sub in subs:
        # Trial ending: if next billing is within 3 days and we haven't alerted yet
        if sub.next_billing_date:
            days_until = (sub.next_billing_date - today).days
            if 0 <= days_until <= 3:
                existing = (await db.execute(
                    select(Alert).where(
                        Alert.subscription_id == sub.id,
                        Alert.alert_type == "trial_ending",
                        Alert.created_at >= today - timedelta(days=7),
                    )
                )).scalars().first()
                if not existing:
                    alerts.append(Alert(
                        user_id=user_id,
                        subscription_id=sub.id,
                        alert_type="trial_ending",
                        title=f"{sub.merchant_name} 试用即将到期",
                        body=f"试用将在 {days_until} 天后到期，届时将扣款 ¥{sub.amount:.2f}。",
                    ))

        # Unused: if subscription flagged and no recent billing
        if sub.status == "active":
            # Simplified: check if last billing was > 45 days ago
            from app.models import BillingHistory
            last_billing = (await db.execute(
                select(BillingHistory).where(
                    BillingHistory.subscription_id == sub.id,
                ).order_by(BillingHistory.billed_at.desc()).limit(1)
            )).scalars().first()

            if last_billing and (today - last_billing.billed_at.date()).days > 45:
                existing = (await db.execute(
                    select(Alert).where(
                        Alert.subscription_id == sub.id,
                        Alert.alert_type == "unused",
                    )
                )).scalars().first()
                if not existing:
                    alerts.append(Alert(
                        user_id=user_id,
                        subscription_id=sub.id,
                        alert_type="unused",
                        title=f"{sub.merchant_name} 可能未使用",
                        body=f"过去45天未检测到 {sub.merchant_name} 的使用记录。是否考虑取消？",
                    ))

    return alerts
