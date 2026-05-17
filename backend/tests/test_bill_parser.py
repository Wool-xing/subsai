import pytest
from app.services.bill_parser import parse_alipay_csv, parse_wechat_csv


ALIPAY_CSV = """交易时间,交易对方,商品说明,收/支,金额
2026-05-01 10:00:00,Netflix,月费订阅,支出,17.00
2026-04-01 10:00:00,Netflix,月费订阅,支出,17.00
2026-05-03 15:30:00,滴滴出行,打车费,支出,25.50
2026-05-02 09:00:00,工资,月薪,收入,15000.00"""


WECHAT_CSV = """交易时间,交易对方,商品,收/支,金额(元)
2026-05-01 12:00:00,QQ音乐,QQ音乐会员,支出,15.00
2026-05-02 18:00:00,美团外卖,午餐,支出,32.00
2026-05-01 08:00:00,转账收款,转账,收入,500.00"""


class TestAlipayParser:
    def test_parses_transactions(self):
        result = parse_alipay_csv(ALIPAY_CSV)
        assert len(result) == 3  # 3支出, 1收入 should be skipped

    def test_excludes_income(self):
        result = parse_alipay_csv(ALIPAY_CSV)
        merchants = [tx["merchant"] for tx in result]
        assert "工资" not in merchants

    def test_extracts_amount(self):
        result = parse_alipay_csv(ALIPAY_CSV)
        assert result[0]["amount"] == 17.00


class TestWechatParser:
    def test_parses_transactions(self):
        result = parse_wechat_csv(WECHAT_CSV)
        assert len(result) == 2

    def test_excludes_income(self):
        result = parse_wechat_csv(WECHAT_CSV)
        amounts = [tx["merchant"] for tx in result]
        assert "转账收款" not in amounts
