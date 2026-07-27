"""
prepare_data.py
----------------
Combines the 9 raw per-league Transfermarkt transfer CSVs (sourced from
https://github.com/ewenme/transfers, which mirrors Transfermarkt.com data)
into a single cleaned dataset used by both the analysis notebook and the
Streamlit dashboard.

Run:  python prepare_data.py
Output: transfers_clean.csv (in this same folder)
"""

import glob
import re
import pandas as pd
import numpy as np

RAW_DIR = "."
OUT_FILE = "transfers_clean.csv"

POSITION_MAP = {
    "Goalkeeper": "Goalkeeper",
    "Centre-Back": "Defender",
    "Left-Back": "Defender",
    "Right-Back": "Defender",
    "Sweeper": "Defender",
    "defence": "Defender",
    "Defence": "Defender",
    "Central Midfield": "Midfielder",
    "Defensive Midfield": "Midfielder",
    "Attacking Midfield": "Midfielder",
    "Right Midfield": "Midfielder",
    "Left Midfield": "Midfielder",
    "midfield": "Midfielder",
    "Centre-Forward": "Attacker",
    "Left Winger": "Attacker",
    "Right Winger": "Attacker",
    "Second Striker": "Attacker",
    "attack": "Attacker",
}

# league_name -> ISO-3 country code, used later for the choropleth map
COUNTRY_ISO3 = {
    "England": "GBR",
    "Germany": "DEU",
    "Netherlands": "NLD",
    "Portugal": "PRT",
    "Spain": "ESP",
    "Italy": "ITA",
    "France": "FRA",
    "Russia": "RUS",
}


def load_raw() -> pd.DataFrame:
    files = glob.glob(f"{RAW_DIR}/*.csv")
    files = [f for f in files if not f.endswith(OUT_FILE)]
    frames = [pd.read_csv(f, low_memory=False) for f in files]
    df = pd.concat(frames, ignore_index=True)
    return df


def classify_fee(fee_raw: str) -> str:
    """Bucket the free-text fee field into a small set of transfer types."""
    if pd.isna(fee_raw):
        return "Unknown"
    f = str(fee_raw).strip().lower()
    if f == "loan transfer":
        return "Loan"
    if f.startswith("end of loan"):
        return "End of loan"
    if f in ("-", "free transfer"):
        return "Free transfer"
    if f == "?":
        return "Fee undisclosed"
    return "Fee disclosed"


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # --- position grouping ---
    df["position_group"] = df["position"].map(POSITION_MAP)
    df["position_group"] = df["position_group"].fillna("Other")

    # --- fee typing / cleaning ---
    df["fee_type"] = df["fee"].apply(classify_fee)
    df["fee_eur_m"] = df["fee_cleaned"]  # already in millions of EUR

    # only keep genuinely disclosed permanent-transfer fees for fee-based $ analysis
    df["fee_known"] = df["fee_type"] == "Fee disclosed"

    # --- season as a sortable start-year int (already have `year`) ---
    df["season_start_year"] = df["year"].astype(int)

    # --- country / iso3 for mapping ---
    df["iso3"] = df["country"].map(COUNTRY_ISO3)

    # --- basic row-level QA ---
    df = df[df["age"].between(14, 45) | df["age"].isna()]  # drop implausible ages
    df["age"] = df["age"].astype("float")

    # tidy dtypes
    df["league_name"] = df["league_name"].astype("category")
    df["country"] = df["country"].astype("category")
    df["position_group"] = df["position_group"].astype("category")
    df["transfer_movement"] = df["transfer_movement"].astype("category")
    df["transfer_period"] = df["transfer_period"].astype("category")
    df["fee_type"] = df["fee_type"].astype("category")

    cols = [
        "player_name", "age", "position", "position_group",
        "club_name", "club_involved_name",
        "transfer_movement", "transfer_period",
        "fee", "fee_type", "fee_eur_m", "fee_known",
        "league_name", "country", "iso3",
        "season", "season_start_year", "year",
    ]
    return df[cols]


def main():
    raw = load_raw()
    print(f"Loaded raw rows: {len(raw):,}")
    cleaned = clean(raw)
    print(f"Cleaned rows:    {len(cleaned):,}")
    cleaned.to_csv(OUT_FILE, index=False)
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()
