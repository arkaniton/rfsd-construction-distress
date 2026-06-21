"""Data loading for the RFSD construction-distress panel.

The processed panel (`data/processed/panel_raw.csv`) is a firm-year table of RSBU
balance-sheet and income-statement line items for the 15 largest Moscow-region
construction developers (OKVED 41/42/43), 2015-2024, extracted from the open
Russian Financial Statements Database (RFSD). See `src/extract_rfsd.py` to
regenerate it from the source parquet files.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

# Only firms we can identify with confidence are labelled; the rest stay as INN.
# INN 7709787790 is Velesstroy LLC (matches the thesis case study: revenue 75->192 bn RUB).
COMPANY_LABELS = {
    7709787790: "Velesstroy",
}

# RSBU line item -> panel column (values are in thousand RUB).
COLS = {
    "revenue": "Выручка_тыс",          # 2110
    "net_profit": "ЧистПрибыль_тыс",    # 2400
    "assets": "Баланс_тыс",            # 1600
    "equity": "Капитал_тыс",           # 1300
    "curr_liab": "КрОбяз_тыс",          # 1500
    "long_liab": "ДолгОбяз_тыс",        # 1400
    "curr_assets": "ОборАктивы_тыс",    # 1200
    "noncurr_assets": "ВнеобАктивы_тыс",  # 1100
    "receivables": "ДебЗадолж_тыс",     # 1230
    "cash": "ДенСредства_тыс",          # 1250
    "st_investments": "КФВ_тыс",        # 1240
    "inventory": "Запасы_тыс",          # 1210
    "sales_profit": "ПрибПродаж_тыс",   # 2200
}


def load_panel() -> pd.DataFrame:
    """Return the firm-year panel with English convenience columns added."""
    df = pd.read_csv(PROCESSED / "panel_raw.csv")
    df = df.rename(columns={"inn": "inn", "Год": "year"})
    for eng, ru in COLS.items():
        df[eng] = pd.to_numeric(df[ru], errors="coerce")
    df["company"] = df["inn"].map(COMPANY_LABELS).fillna("Firm " + df["inn"].astype(str))
    return df.sort_values(["inn", "year"]).reset_index(drop=True)


def velesstroy_revenue() -> pd.Series:
    """Velesstroy annual revenue (bn RUB) indexed by year — thesis case study series."""
    df = load_panel()
    v = df[df["inn"] == 7709787790].set_index("year")["revenue"].sort_index()
    return (v / 1_000_000).rename("revenue_bn_rub")  # thousand RUB -> bn RUB
