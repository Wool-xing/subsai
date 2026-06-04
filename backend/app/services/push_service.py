"""Expo Push Notification service — sends push notifications to registered devices."""
import logging
from typing import Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PushToken

EXPO_PUSH_API = "https://exp.host/--/api/v2/push/send"

logger = logging.getLogger(__name__)


async def send_push(
    db: AsyncSession,
    user_id: str,
    title: str,
    body: str,
    data: Optional[dict] = None,
) -> int:
    """Send push notification to all active devices of a user. Returns count sent."""
    result = await db.execute(
        select(PushToken).where(
            PushToken.user_id == user_id,
            PushToken.is_active == True,
        )
    )
    tokens = result.scalars().all()
    if not tokens:
        return 0

    messages = []
    for pt in tokens:
        msg = {
            "to": pt.token,
            "title": title,
            "body": body,
            "sound": "default",
            "priority": "high",
        }
        if data:
            msg["data"] = data
        messages.append(msg)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(EXPO_PUSH_API, json=messages)
            if resp.status_code != 200:
                logger.warning("Expo push failed: %s %s", resp.status_code, resp.text)
                return 0

            # Check for invalid tokens in response
            receipt = resp.json()
            if isinstance(receipt, dict) and "data" in receipt:
                for i, item in enumerate(receipt["data"]):
                    if item.get("status") == "error":
                        err = item.get("details", {}).get("error", "")
                        if err == "DeviceNotRegistered":
                            # Use the original push token (not Expo ticket ID)
                            if i < len(tokens):
                                await _deactivate_token(db, tokens[i].token)

            return len(messages)
    except Exception:
        logger.exception("Failed to send push notification")
        return 0


async def _deactivate_token(db: AsyncSession, token_str: str, platform: str):
    result = await db.execute(
        select(PushToken).where(
            PushToken.token == token_str,
            PushToken.platform == platform,
        )
    )
    pt = result.scalars().first()
    if pt:
        pt.is_active = False
        await db.commit()
