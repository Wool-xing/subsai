from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import TaxRecord, IncomeRecord, User
from app.services.income_ai import tax_saving_tips
from app.services.tax_estimator import estimate_tax

router = APIRouter(prefix="/tax", tags=["tax"])


@router.get("/summary")
async def tax_summary(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    records = (await db.execute(
        select(IncomeRecord).where(IncomeRecord.user_id == user.id)
    )).scalars().all()

    record_dicts = [{"amount": r.amount_cny or r.amount, "transaction_at": str(r.transaction_at), "category": r.category} for r in records]

    tax_records = (await db.execute(
        select(TaxRecord).where(TaxRecord.user_id == user.id).order_by(TaxRecord.tax_year.desc())
    )).scalars().all()

    if not record_dicts:
        return {
            "current_year_income": 0,
            "taxable_income": 0,
            "estimated_tax": 0,
            "effective_rate": 0,
            "tax_bracket": "N/A",
            "threshold_used": 60000,
            "deductions": 0,
            "quarterly_income": {},
            "tax_records": [],
            "ai_tips": [],
        }

    # Use smart tax estimator (progressive rate)
    estimation = estimate_tax(record_dicts)

    return {
        "current_year_income": estimation.get("total_income", 0),
        "taxable_income": estimation.get("taxable_income", 0),
        "estimated_tax": estimation.get("estimated_tax", 0),
        "effective_rate": estimation.get("effective_rate", 0),
        "tax_bracket": estimation.get("tax_bracket", "N/A"),
        "threshold_used": estimation.get("threshold_used", 60000),
        "deductions": estimation.get("deductions", 0),
        "quarterly_income": estimation.get("quarterly_income", {}),
        "tax_records": [{"id": str(r.id), "tax_year": r.tax_year, "tax_quarter": r.tax_quarter, "estimated_tax": r.estimated_tax, "actual_tax": r.actual_tax, "filing_status": r.filing_status} for r in tax_records],
        "ai_tips": estimation.get("ai_tips", []),
    }


@router.get("/estimate")
async def tax_estimate(tax_year: int = 2026, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Detailed tax estimate for a specific year."""
    records = (await db.execute(
        select(IncomeRecord).where(IncomeRecord.user_id == user.id)
    )).scalars().all()

    record_dicts = [{"amount": r.amount_cny or r.amount, "transaction_at": str(r.transaction_at), "category": r.category} for r in records]
    return estimate_tax(record_dicts, tax_year)
