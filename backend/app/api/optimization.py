"""AI optimization endpoint for subscription analysis."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User, OptimizationSuggestion
from app.services.optimization_service import generate_optimizations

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
