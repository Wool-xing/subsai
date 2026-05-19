"""AI optimization endpoint for subscription analysis + price tracking + cancel guides."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User, OptimizationSuggestion, Subscription
from app.services.optimization_service import generate_optimizations
from app.services.price_tracker import check_all_subscriptions, find_service

router = APIRouter(prefix="/optimization", tags=["optimization"])


@router.post("/")
async def run_optimization(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    suggestions = await generate_optimizations(db, str(user.id))
    return {"suggestions": suggestions}


@router.get("/")
async def get_optimizations(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    suggestions = await generate_optimizations(db, str(user.id))
    return {"suggestions": suggestions}


@router.put("/{opt_id}/dismiss")
async def dismiss_optimization(
    opt_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    opt = (await db.execute(
        select(OptimizationSuggestion).where(
            OptimizationSuggestion.id == opt_id,
            OptimizationSuggestion.user_id == user.id,
        )
    )).scalars().first()
    if not opt:
        raise HTTPException(status_code=404, detail="Suggestion not found")
    opt.is_dismissed = True
    await db.commit()
    return {"detail": "ok"}


@router.put("/{opt_id}/apply")
async def apply_optimization(
    opt_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Apply an optimization — mark subscription for review."""
    opt = (await db.execute(
        select(OptimizationSuggestion).where(
            OptimizationSuggestion.id == opt_id,
            OptimizationSuggestion.user_id == user.id,
        )
    )).scalars().first()
    if not opt:
        raise HTTPException(status_code=404, detail="Suggestion not found")
    opt.is_dismissed = True
    await db.commit()
    return {"detail": "applied", "message": f"已采纳建议：{opt.title}，预计每年节省¥{opt.potential_savings:.0f}"}


@router.get("/price-check")
async def price_check(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Check all subscriptions against market prices for overpay detection."""
    subs = (await db.execute(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.status == "active")
    )).scalars().all()
    if not subs:
        return {"checked": 0, "overpaying_count": 0, "details": []}
    return check_all_subscriptions(list(subs))


@router.get("/cancel-guide/{merchant_name}")
async def cancel_guide(merchant_name: str):
    """Get cancellation guide for a subscription service."""
    service = find_service(merchant_name)
    if not service:
        # Generate AI guide
        from app.services.ai_client import chat
        prompt = f"""如何取消 {merchant_name} 的订阅？请给出3步以内的取消步骤。用中文回答。"""
        ai_steps = chat(prompt, system="你是订阅管理助手，提供简洁的取消订阅指引。")
        return {
            "found": False,
            "service": merchant_name,
            "cancel_url": "",
            "cancel_steps": [ai_steps] if ai_steps else ["建议访问该服务官网，查找账户设置中的订阅管理页面。"],
            "source": "ai",
        }

    return {
        "found": True,
        "service": service.get("service_key", merchant_name),
        "cancel_url": service.get("cancel_url", ""),
        "cancel_steps": service.get("cancel_steps", []),
        "category": service.get("category", ""),
        "source": "market_data",
    }
