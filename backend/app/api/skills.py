from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import SkillProfile, User
from app.services.freelancer_tools import match_skills_to_market, generate_contract, generate_tax_checklist

router = APIRouter(prefix="/skills", tags=["skills"])

@router.get("/profile")
async def skill_profile(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    skills = (await db.execute(
        select(SkillProfile).where(SkillProfile.user_id == user.id).limit(100)
    )).scalars().all()

    return {
        "skills": skills,
        "skill_count": len(skills),
        "top_skills": sorted(skills, key=lambda s: s.proficiency_level, reverse=True)[:5],
    }

@router.post("/assess")
async def assess_skills(skills_data: list[dict], user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    for s in skills_data:
        existing = (await db.execute(
            select(SkillProfile).where(SkillProfile.user_id == user.id, SkillProfile.skill_name == s["name"])
        )).scalars().first()
        if existing:
            existing.proficiency_level = s.get("level", existing.proficiency_level)
        else:
            db.add(SkillProfile(user_id=user.id, skill_name=s["name"], proficiency_level=s.get("level", 1), is_ai_inferred=False))
    await db.commit()
    return {"assessed": len(skills_data)}


@router.get("/market")
async def market_matching(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Match user skills to market demand and rates."""
    skills = (await db.execute(select(SkillProfile).where(SkillProfile.user_id == user.id))).scalars().all()
    skill_names = [s.skill_name for s in skills]
    return match_skills_to_market(skill_names)


@router.post("/contract")
async def contract_generator(data: dict):
    """Generate freelance contract template."""
    project_type = data.get("project_type", "general")
    params = {
        "project_name": data.get("project_name", "项目"),
        "total_amount": data.get("total_amount", 0),
        "phases": data.get("phases", 2),
        "payment_schedule": data.get("payment_schedule", "签约50%，验收50%"),
        "deadline": data.get("deadline", "待定"),
        "penalty_pct": data.get("penalty_pct", "0.1"),
        "ip_terms": data.get("ip_terms", "项目成果的知识产权归甲方所有，乙方保留署名权"),
        "confidentiality_period": data.get("confidentiality_period", 3),
        "arbitration_city": data.get("arbitration_city", "北京"),
        "service_description": data.get("service_description", "专业服务"),
        "start_date": data.get("start_date", str(date.today())),
        "end_date": data.get("end_date", str(date.today() + timedelta(days=30))),
        "duration_days": data.get("duration_days", 30),
        "rate_type": data.get("rate_type", "按项目固定价"),
        "feedback_days": data.get("feedback_days", 3),
        "design_type": data.get("design_type", "UI"),
        "deliverables": data.get("deliverables", "设计稿及源文件"),
        "revision_rounds": data.get("revision_rounds", 3),
        "first_draft_deadline": data.get("first_draft_deadline", "待定"),
        "final_deadline": data.get("final_deadline", "待定"),
        "payment_method": data.get("payment_method", "银行转账"),
        "client_name": data.get("client_name", "甲方"),
        "freelancer_name": data.get("freelancer_name", "乙方"),
    }
    return generate_contract(project_type, params)


@router.get("/tax-checklist")
async def tax_checklist(tax_year: int = None):
    """Get tax filing checklist for freelancers."""
    return generate_tax_checklist(tax_year)
