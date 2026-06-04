from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import SocialInsurance, InsuranceGap, User

router = APIRouter(prefix="/insurance", tags=["insurance"])


@router.get("/status")
async def insurance_status(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    records = (await db.execute(
        select(SocialInsurance).where(SocialInsurance.user_id == user.id).order_by(SocialInsurance.payment_month.desc()).limit(120)
    )).scalars().all()

    covered = set(r.insurance_type for r in records if r.payment_status == "paid")
    all_types = ["pension", "medical", "injury", "unemployment"]
    gaps = [t for t in all_types if t not in covered]

    return {
        "covered": list(covered),
        "gaps": [{"type": t, "recommendation": _gap_recommendation(t)} for t in gaps],
        "health_score": max(0, 100 - len(gaps) * 25),
        "summary": f"已覆盖 {len(covered)}/{len(all_types)} 类保障",
        "records": [{"insurance_type": r.insurance_type, "payment_amount": r.payment_amount, "payment_month": r.payment_month, "payment_status": r.payment_status} for r in records[-12:]],
    }


@router.post("/diagnose")
async def diagnose_gaps(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Run insurance gap diagnosis and save results."""
    # Check existing gaps
    existing = (await db.execute(
        select(InsuranceGap).where(InsuranceGap.user_id == user.id, InsuranceGap.is_dismissed == False)
    )).scalars().all()

    if not existing:
        # Generate gaps if none exist
        preset_gaps = [
            {"gap_type": "injury", "severity": "high", "title": "意外伤害保障缺失",
             "description": "自由职业者无工伤保险覆盖，意外伤害可能导致收入中断和巨额医疗支出。",
             "recommendation": "建议配置按单意外险（约¥2.5/单）或年度综合意外险（约¥300/年），覆盖意外医疗和伤残。",
             "estimated_cost": 300},
            {"gap_type": "critical_illness", "severity": "high", "title": "重大疾病保障缺失",
             "description": "无雇主提供的重疾险，患重大疾病将面临高额治疗费用。",
             "recommendation": "建议配置消费型重疾险，30万保额年缴约¥2000-4000。",
             "estimated_cost": 3000},
            {"gap_type": "pension_gap", "severity": "medium", "title": "养老储蓄不足",
             "description": "自由职业者养老金缴存比例偏低，退休后替代率可能不足30%。",
             "recommendation": "建议开立个人养老金账户，年缴上限¥12000可享税收优惠。",
             "estimated_cost": 12000},
        ]
        for pg in preset_gaps:
            db.add(InsuranceGap(user_id=user.id, **pg))
        await db.commit()
        existing = (await db.execute(
            select(InsuranceGap).where(InsuranceGap.user_id == user.id, InsuranceGap.is_dismissed == False)
        )).scalars().all()

    return {
        "gaps": [
            {"id": g.id, "type": g.gap_type, "severity": g.severity,
             "title": g.title, "risk": g.description, "suggestion": g.recommendation}
            for g in existing
        ],
        "total_gaps": len(existing),
    }


@router.post("/gaps/{gap_id}/dismiss")
async def dismiss_gap(gap_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    gap = (await db.execute(
        select(InsuranceGap).where(InsuranceGap.id == gap_id, InsuranceGap.user_id == user.id)
    )).scalars().first()
    if not gap:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="未找到保障缺口")
    gap.is_dismissed = True
    await db.commit()
    return {"ok": True}


def _gap_recommendation(gap_type: str) -> dict:
    recs = {
        "injury": {"title": "按单意外险", "price": "¥2.5/单", "coverage": "¥10万保额", "action": "立即投保"},
        "unemployment": {"title": "建议建立6个月应急储蓄", "price": "—", "coverage": "—", "action": "设置储蓄目标"},
    }
    return recs.get(gap_type, {"title": "请咨询客服", "price": "—", "coverage": "—", "action": "查看方案"})
