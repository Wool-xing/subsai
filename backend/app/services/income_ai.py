"""AI-powered income analysis and tax optimization."""
from .ai_client import chat


def analyze_income_trend(monthly_data: list[dict]) -> str:
    """Generate AI analysis of income trends."""
    lines = [f"{m.get('month','?')}: ¥{m.get('total',0):.2f} ({m.get('platform','?')})" for m in monthly_data[:6]]
    prompt = f"分析自由职业者收入趋势并给1条优化建议（30字内）：\n" + "\n".join(lines)
    ai = chat(prompt, system="你是自由职业税务顾问，建议简洁实用。")
    return ai.strip() if ai else "收入趋势稳定，建议持续跟踪并预留15%作为预估税款。"


def tax_saving_tips(annual_income: float, has_insurance: bool = False) -> list[str]:
    """Generate AI tax saving suggestions."""
    prompt = f"年收入¥{annual_income:.0f}的中国自由职业者，{'有' if has_insurance else '无'}社保，给2-3条合法省税建议（每条<20字）。返回JSON数组字符串。"
    ai = chat(prompt, system="你是中国税务专家，建议合法合规。")
    if ai:
        import json
        try:
            tips = json.loads(ai.strip().lstrip("```json").rstrip("```"))
            return tips if isinstance(tips, list) else [ai.strip()]
        except (json.JSONDecodeError, ValueError):
            return [ai.strip()]
    tips = []
    if annual_income > 60000:
        tips.append("申报专项附加扣除（子女教育/赡养老人/房贷）")
    if not has_insurance:
        tips.append("以灵活就业身份缴纳社保可税前扣除")
    tips.append("保留所有业务相关票据用于成本抵扣")
    return tips
