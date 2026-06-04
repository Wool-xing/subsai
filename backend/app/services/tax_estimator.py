"""Regional tax estimator — delegates to pluggable TaxEngine per jurisdiction."""
import sys
from pathlib import Path
from app.core._shared_path import setup_shared_path
setup_shared_path()
from _shared.regional.tax import get_tax_engine


def estimate_tax(income_records: list[dict], tax_year: int = None, region_code: str = "CN") -> dict:
    """Estimate annual tax. Region-aware via pluggable TaxEngine.

    region_code: "CN" (China progressive 3%-45%), "US" (SE + federal), "XX" (flat 20%).
    """
    engine = get_tax_engine(region_code)
    return engine.estimate_tax(income_records, tax_year)
