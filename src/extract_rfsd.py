"""Reproduce data/processed/panel_raw.csv from the open RFSD source.

Source
------
RFSD — Russian Financial Statements Database (firm-level RSBU statements).
  HuggingFace: irlspbru/RFSD  ·  License: CC BY 4.0
  Bondarkov, Ledenev & Skougarevskiy (2025), *Scientific Data*,
  doi:10.1038/s41597-025-05150-1

The full database is ~50 GB. This script reads the per-year parquet files you have
downloaded locally (one file per year, e.g. `2015.parquet`), keeps the 15 largest
Moscow-region construction developers (OKVED 41/42/43), maps the RSBU line items we
need, and writes the tidy firm-year panel used by the rest of the project.

Usage
-----
    python src/extract_rfsd.py --src ~/rfsd_parquet --years 2015 2024
"""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

# 15 largest Moscow-region developers covered by the study panel.
TARGET_INNS = [
    "7701380579", "7701394860", "7702599998", "7704539433", "7708185129",
    "7709602209", "7709787790", "7710914330", "7713011336", "7721604869",
    "7722739668", "7729355935", "7729755852", "7729762641", "7745000111",
]

# RFSD column -> output panel column (kopeck-free thousand-RUB line items).
LINE_MAP = {
    "line_2110": "Выручка_тыс", "line_2400": "ЧистПрибыль_тыс",
    "line_1600": "Баланс_тыс",  "line_1300": "Капитал_тыс",
    "line_1500": "КрОбяз_тыс",  "line_1400": "ДолгОбяз_тыс",
    "line_1200": "ОборАктивы_тыс", "line_1100": "ВнеобАктивы_тыс",
    "line_1230": "ДебЗадолж_тыс", "line_1250": "ДенСредства_тыс",
    "line_1240": "КФВ_тыс", "line_1210": "Запасы_тыс", "line_2200": "ПрибПродаж_тыс",
}
READ_COLS = ["inn", "okved", "region"] + list(LINE_MAP)


def load_year(path: Path, year: int) -> pd.DataFrame:
    df = pd.read_parquet(path, columns=[c for c in READ_COLS if c], engine="pyarrow")
    df["inn"] = df["inn"].astype(str).str.strip()
    df = df[df["inn"].isin(TARGET_INNS)].copy()
    df["Год"] = year
    return df


def main(src: Path, y0: int, y1: int, out: Path):
    frames = []
    for yr in range(y0, y1 + 1):
        f = src / f"{yr}.parquet"
        if not f.exists():
            print(f"  skip {yr}: {f} not found")
            continue
        frames.append(load_year(f, yr))
        print(f"  {yr}: {len(frames[-1])} firms")
    panel = pd.concat(frames, ignore_index=True)
    panel = panel.rename(columns=LINE_MAP)
    cols = ["inn", "Год", "okved", "region"] + list(LINE_MAP.values())
    panel = panel[cols].sort_values(["inn", "Год"]).reset_index(drop=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(out, index=False)
    print(f"✅ wrote {out} — {len(panel)} firm-years, {panel['inn'].nunique()} firms")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True, help="dir with <year>.parquet files")
    ap.add_argument("--years", type=int, nargs=2, default=[2015, 2024])
    ap.add_argument("--out", type=Path,
                    default=Path(__file__).resolve().parents[1] / "data/processed/panel_raw.csv")
    a = ap.parse_args()
    main(a.src, a.years[0], a.years[1], a.out)
