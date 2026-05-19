"""Regional bill parser — delegates to pluggable BillParser per payment ecosystem.

Supports: Alipay/WeChat (CN), PayPal/Venmo (US), generic bank CSV (all regions).
"""
import sys
from pathlib import Path

_shared_root = Path(__file__).resolve().parent.parent.parent.parent.parent
if str(_shared_root) not in sys.path:
    sys.path.insert(0, str(_shared_root))
from _shared.regional.billing import get_bill_parser


def parse_transactions(source_type: str, content: str, region_code: str = "CN") -> list[dict]:
    """Parse transaction CSV. Region-aware via pluggable BillParser.

    source_type: "alipay", "wechat", "bank", "paypal", "venmo"
    region_code: "CN" (Alipay/WeChat columns), "XX" (PayPal/Venmo/intl bank columns).
    """
    parser = get_bill_parser(region_code)
    return parser.parse(source_type, content)


# Backwards-compatible convenience functions
def parse_alipay_csv(content: str) -> list[dict]:
    return parse_transactions("alipay", content, "CN")


def parse_wechat_csv(content: str) -> list[dict]:
    return parse_transactions("wechat", content, "CN")


def parse_bank_csv(content: str, region_code: str = "CN") -> list[dict]:
    return parse_transactions("bank", content, region_code)
