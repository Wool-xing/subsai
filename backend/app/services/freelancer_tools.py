"""Freelancer tools — contract generator, anomaly detection, skill matching, tax checklist."""
from datetime import date, timedelta
from statistics import mean, stdev
from collections import defaultdict


# ── Contract Template Generator ──

CONTRACT_TEMPLATES = {
    "project": {
        "title": "项目委托开发合同",
        "clauses": [
            "甲方委托乙方完成「{project_name}」项目，具体需求见附件《需求说明书》。",
            "项目总费用 ¥{total_amount}，分{phases}期支付：{payment_schedule}",
            "交付时间：{deadline}，每延迟一天扣除合同金额的{penalty_pct}%。",
            "知识产权：{ip_terms}",
            "保密条款：乙方对甲方提供的商业信息和技术资料负有保密义务，保密期{confidentiality_period}年。",
            "争议解决：双方协商不成，提交{arbitration_city}仲裁委员会仲裁。",
        ]
    },
    "consulting": {
        "title": "咨询服务合同",
        "clauses": [
            "乙方为甲方提供{service_description}咨询服务。",
            "服务期限：{start_date} 至 {end_date}，共计{duration_days}天。",
            "咨询费用：¥{total_amount}（{rate_type}）。",
            "乙方每周提交工作进展报告，甲方在{feedback_days}个工作日内反馈。",
            "服务成果的知识产权归甲方所有。",
        ]
    },
    "design": {
        "title": "设计服务合同",
        "clauses": [
            "甲方委托乙方完成{design_type}设计，包括：{deliverables}。",
            "设计费用 ¥{total_amount}，修改次数不超过{revision_rounds}轮。",
            "初稿交付：{first_draft_deadline}，终稿交付：{final_deadline}。",
            "乙方保证设计作品不侵犯第三方知识产权。",
        ]
    },
    "general": {
        "title": "自由职业服务合同",
        "clauses": [
            "乙方为甲方提供{service_description}服务。",
            "服务费用总计 ¥{total_amount}（{rate_type}）。",
            "付款方式：{payment_method}",
            "服务期限：自{start_date}起至{end_date}止。",
            "双方协商一致可提前终止合同，已完成工作按比例结算。",
        ]
    },
}


def generate_contract(project_type: str, params: dict) -> dict:
    """Generate a freelance contract based on project type."""
    template = CONTRACT_TEMPLATES.get(project_type, CONTRACT_TEMPLATES["general"])

    clauses = []
    for clause in template["clauses"]:
        try:
            filled = clause.format(**params)
            clauses.append(filled)
        except KeyError:
            clauses.append(clause)

    return {
        "title": template["title"].format(**params) if "{" in template["title"] else template["title"],
        "parties": {"party_a": params.get("client_name", "甲方"), "party_b": params.get("freelancer_name", "乙方")},
        "clauses": clauses,
        "signing_date": str(date.today()),
        "disclaimer": "本模板由AI生成，仅供参考。正式签约前建议请律师审核。",
    }


# ── Income Anomaly Detection ──


def detect_income_anomalies(records: list[dict]) -> dict:
    """Detect anomalies in income patterns — sudden drops, unusual spikes, missing expected payments."""
    if len(records) < 6:
        return {"has_anomalies": False, "anomalies": [], "insights": ["数据量不足，需要至少6条记录进行分析"]}

    amounts = [r.get("amount", 0) for r in records]
    avg = mean(amounts)
    std = stdev(amounts) if len(amounts) >= 3 else 0

    anomalies = []
    insights = []

    for i, r in enumerate(records):
        z = (r["amount"] - avg) / std if std > 0 else 0
        if abs(z) > 2.5:
            anomalies.append({
                "record": r,
                "z_score": round(z, 1),
                "type": "spike" if z > 0 else "drop",
                "message": f"{'异常高收入' if z > 0 else '异常低收入'} ¥{r['amount']:.0f}（偏离均值 {abs(z):.1f}σ）",
            })

    # Check monthly consistency
    by_month = defaultdict(float)
    for r in records:
        m = str(r.get("transaction_at", ""))[:7]
        by_month[m] += r.get("amount", 0)

    months = sorted(by_month.keys())
    if len(months) >= 3:
        recent_3 = [by_month[m] for m in months[-3:]]
        if min(recent_3) < mean(recent_3) * 0.5:
            insights.append("最近3个月收入出现明显下滑，建议检查客户流失或项目断档情况")

        # Missing consistent client
        by_source = defaultdict(list)
        for r in records:
            by_source[r.get("source_platform", "unknown")].append(r["amount"])
        for source, amounts_list in by_source.items():
            if len(amounts_list) >= 3 and amounts_list[-1] == 0:
                anomalies.append({"type": "source_lost", "message": f"「{source}」渠道最近无收入，可能已中断"})

    return {
        "has_anomalies": len(anomalies) > 0,
        "anomalies": anomalies[:10],
        "insights": insights,
        "avg_amount": round(avg, 2),
        "std_amount": round(std, 2),
    }


# ── Skill Marketplace Matching ──

MARKET_RATES = {
    "python": {"rate_low": 200, "rate_high": 500, "demand": "high", "trend": "rising"},
    "react": {"rate_low": 200, "rate_high": 450, "demand": "high", "trend": "stable"},
    "vue": {"rate_low": 150, "rate_high": 400, "demand": "medium", "trend": "stable"},
    "golang": {"rate_low": 300, "rate_high": 600, "demand": "high", "trend": "rising"},
    "flutter": {"rate_low": 200, "rate_high": 450, "demand": "medium", "trend": "rising"},
    "ui设计": {"rate_low": 150, "rate_high": 400, "demand": "high", "trend": "stable"},
    "ux设计": {"rate_low": 200, "rate_high": 500, "demand": "high", "trend": "rising"},
    "写作": {"rate_low": 100, "rate_high": 300, "demand": "medium", "trend": "declining"},
    "翻译": {"rate_low": 80, "rate_high": 250, "demand": "medium", "trend": "declining"},
    "视频剪辑": {"rate_low": 150, "rate_high": 400, "demand": "high", "trend": "rising"},
    "数据分析": {"rate_low": 250, "rate_high": 600, "demand": "high", "trend": "rising"},
    "项目管理": {"rate_low": 200, "rate_high": 500, "demand": "high", "trend": "stable"},
    "ai工程师": {"rate_low": 400, "rate_high": 1000, "demand": "very_high", "trend": "rising"},
    "prompt工程": {"rate_low": 200, "rate_high": 500, "demand": "high", "trend": "rising"},
}


def match_skills_to_market(skills: list[str]) -> dict:
    """Match freelancer skills to market demand and rate data."""
    matches = []
    high_value_skills = []
    total_rate_range = [0, 0]

    for skill in skills:
        skill_lower = skill.lower().strip()
        market = None
        for key, data in MARKET_RATES.items():
            if key in skill_lower or skill_lower in key:
                market = data
                break

        if market:
            matches.append({"skill": skill, "rate_low": market["rate_low"], "rate_high": market["rate_high"], "demand": market["demand"], "trend": market["trend"]})
            total_rate_range[0] += market["rate_low"]
            total_rate_range[1] += market["rate_high"]
            if market["demand"] in ("high", "very_high"):
                high_value_skills.append(skill)
        else:
            matches.append({"skill": skill, "rate_low": 100, "rate_high": 300, "demand": "unknown", "trend": "unknown"})

    insights = []
    if high_value_skills:
        insights.append(f"高需求技能: {', '.join(high_value_skills[:5])}，建议重点发展")
    rising = [m["skill"] for m in matches if m["trend"] == "rising"]
    declining = [m["skill"] for m in matches if m["trend"] == "declining"]
    if rising:
        insights.append(f"上升趋势技能: {', '.join(rising[:3])}")
    if declining:
        insights.append(f"下降趋势技能: {', '.join(declining[:3])}，AI可能替代，建议转型")
    if len(skills) < 3:
        insights.append("技能数量较少，建议拓展1-2个互补技能，提高市场竞争力")

    return {
        "skills_matched": matches,
        "total_rate_range": {"min_daily": total_rate_range[0], "max_daily": total_rate_range[1], "min_monthly": total_rate_range[0] * 22, "max_monthly": total_rate_range[1] * 22},
        "high_value_skills": high_value_skills,
        "insights": insights,
    }


# ── Tax Filing Checklist ──

def generate_tax_checklist(tax_year: int = None) -> dict:
    """Generate quarterly tax filing checklist for freelancers."""
    if tax_year is None:
        tax_year = date.today().year

    return {
        "tax_year": tax_year,
        "key_dates": [
            {"deadline": f"{tax_year}-03-31", "event": "经营所得个税汇算清缴（上年度）"},
            {"deadline": f"{tax_year}-04-15", "event": "Q1 增值税申报（如适用）"},
            {"deadline": f"{tax_year}-06-30", "event": "综合所得个税汇算清缴截止"},
            {"deadline": f"{tax_year}-07-15", "event": "Q2 增值税申报（如适用）"},
            {"deadline": f"{tax_year}-10-15", "event": "Q3 增值税申报（如适用）"},
            {"deadline": f"{tax_year}-12-31", "event": "个人养老金缴存截止（抵税）"},
            {"deadline": f"{tax_year+1}-01-15", "event": "Q4 增值税申报（如适用）"},
        ],
        "checklist": [
            "✅ 保存所有收入记录（银行流水/微信/支付宝/合同）",
            "✅ 保留业务相关支出凭证（设备/软件/房租/差旅）",
            "✅ 确认社保缴纳状态（养老+医疗）",
            "✅ 检查是否符合增值税小规模纳税人免税条件",
            "✅ 如注册个体户：准备经营所得汇算资料",
            "✅ 准备专项附加扣除材料（房贷/房租/子女教育/赡养老人/继续教育/大病医疗）",
            "✅ 个人养老金缴存（年上限¥12000，全额税前扣除）",
            "✅ 下载上年度完税证明留存",
        ],
        "freelancer_tips": [
            "收入不稳定年份可申请延期缴税",
            "跨年度项目注意收入确认时点",
            "境外收入需自行申报，注意避免双重征税",
            "年收入>12万建议聘请专业税务顾问",
        ],
    }
