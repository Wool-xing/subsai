"""Unit tests for freelancer_tools — contract generator, anomaly detection, skill matching."""
from app.services.freelancer_tools import (
    generate_contract,
    detect_income_anomalies,
    match_skills_to_market,
    generate_tax_checklist,
)


class TestGenerateContract:
    def test_project_contract(self):
        result = generate_contract("project", {
            "project_name": "电商App", "total_amount": 50000, "phases": 3,
            "payment_schedule": "30%-40%-30%", "deadline": "2026-08-01",
            "penalty_pct": "0.1", "ip_terms": "甲方所有",
            "confidentiality_period": 3, "arbitration_city": "上海",
        })
        assert "电商App" in str(result["clauses"])
        assert len(result["clauses"]) >= 4
        assert result["disclaimer"]

    def test_general_contract_fallback(self):
        result = generate_contract("unknown_type", {"service_description": "测试"})
        assert result["title"]

    def test_consulting_contract(self):
        result = generate_contract("consulting", {
            "service_description": "战略咨询", "total_amount": 30000,
            "start_date": "2026-06-01", "end_date": "2026-12-01",
            "duration_days": 180, "rate_type": "按项目", "feedback_days": 3,
        })
        assert "咨询" in result["title"]

    def test_design_contract(self):
        result = generate_contract("design", {
            "design_type": "UI", "deliverables": "设计稿",
            "total_amount": 20000, "revision_rounds": 3,
            "first_draft_deadline": "2026-07-01", "final_deadline": "2026-08-01",
        })
        assert "设计" in result["title"]

    def test_includes_parties(self):
        result = generate_contract("project", {"client_name": "ACME", "freelancer_name": "张三"})
        assert result["parties"]["party_a"] == "ACME"
        assert result["parties"]["party_b"] == "张三"


class TestDetectIncomeAnomalies:
    def test_not_enough_data(self):
        records = [{"amount": 5000, "source_platform": "w", "transaction_at": "2026-06-01"}]
        result = detect_income_anomalies(records)
        assert result["has_anomalies"] is False
        assert "数据量不足" in result["insights"][0]

    def test_stable_income_no_anomaly(self):
        records = [
            {"amount": 5000, "source_platform": "w", "transaction_at": f"2026-0{i:02d}-01"}
            for i in range(1, 10)
        ]
        result = detect_income_anomalies(records)
        assert result["has_anomalies"] is False

    def test_spike_detection(self):
        """Very large outlier relative to small base should trigger spike."""
        records = [
            {"amount": 10, "source_platform": "w", "transaction_at": f"2026-{i:02d}-01"}
            for i in range(1, 9)
        ]
        records.append({"amount": 10000, "source_platform": "w", "transaction_at": "2026-09-01"})
        result = detect_income_anomalies(records)
        assert result["has_anomalies"] is True, f"Expected anomalies, got: {result}"


class TestMatchSkillsToMarket:
    def test_known_skill(self):
        result = match_skills_to_market(["python"])
        assert len(result["skills_matched"]) == 1
        assert result["skills_matched"][0]["demand"] == "high"

    def test_ai_engineer_top_rate(self):
        result = match_skills_to_market(["ai工程师"])
        assert result["skills_matched"][0]["rate_high"] >= 800

    def test_unknown_skill_default(self):
        result = match_skills_to_market(["obscure_skill"])
        assert result["skills_matched"][0]["demand"] == "unknown"

    def test_multiple_skills(self):
        result = match_skills_to_market(["python", "react", "写作"])
        assert len(result["skills_matched"]) == 3

    def test_insights_generated(self):
        result = match_skills_to_market(["python", "react"])
        assert len(result["insights"]) > 0

    def test_few_skills_insight(self):
        result = match_skills_to_market(["python"])
        assert any("较少" in i for i in result["insights"])

    def test_monthly_rate_calculation(self):
        result = match_skills_to_market(["python"])
        daily = result["skills_matched"][0]["rate_low"]
        assert result["total_rate_range"]["min_monthly"] == daily * 22


class TestGenerateTaxChecklist:
    def test_default_year(self):
        result = generate_tax_checklist()
        assert result["tax_year"] >= 2026
        assert len(result["key_dates"]) >= 5
        assert len(result["checklist"]) >= 5

    def test_specific_year(self):
        result = generate_tax_checklist(2026)
        assert result["tax_year"] == 2026
        assert any("2026-03-31" in d["deadline"] for d in result["key_dates"])
