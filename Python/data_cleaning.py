
import pandas as pd
import csv
from pathlib import Path

# =====================================================
# IPL DATA CLEANING AND DATA CONSOLIDATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "Dataset" / "raw" / "ipl_male_csv2"
PROCESSED_DIR = BASE_DIR / "Dataset" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("          IPL DATA CLEANING AND CONSOLIDATION")
print("=" * 65)

# -----------------------------------------------------
# STEP 1: READ MATCH METADATA
# -----------------------------------------------------

matches = []

info_files = sorted(RAW_DIR.glob("*_info.csv"))

for file_path in info_files:

    metadata = {}

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.reader(file)

        for row in reader:

            if len(row) < 3 or row[0] != "info":
                continue

            key = row[1]
            value = row[2]

            if key == "team":
                metadata.setdefault("teams", []).append(value)

            elif key == "player":
                continue

            elif key in ["umpire", "reserve_umpire", "tv_umpire"]:
                continue

            else:
                metadata[key] = value

    # Include only seasons from 2008 to 2025
    season = metadata.get("season", "")

    if season == "2026":
        continue

    if metadata:
        matches.append(metadata)

matches_df = pd.DataFrame(matches)

# -----------------------------------------------------
# STEP 2: READ ALL DELIVERY FILES
# -----------------------------------------------------

delivery_frames = []

delivery_files = sorted([
    file for file in RAW_DIR.glob("*.csv")
    if not file.name.endswith("_info.csv")
    and file.stem != "all_matches"
])

for file_path in delivery_files:

    df = pd.read_csv(file_path)

    # Exclude 2026 deliveries
    if "season" in df.columns:
        df = df[df["season"].astype(str) != "2026"]

    if not df.empty:
        delivery_frames.append(df)

deliveries_df = pd.concat(
    delivery_frames,
    ignore_index=True
)

# -----------------------------------------------------
# STEP 3: SAVE CONSOLIDATED FILES
# -----------------------------------------------------

matches_path = PROCESSED_DIR / "matches.csv"
deliveries_path = PROCESSED_DIR / "deliveries.csv"

matches_df.to_csv(matches_path, index=False)
deliveries_df.to_csv(deliveries_path, index=False)

# -----------------------------------------------------
# STEP 4: DISPLAY RESULTS
# -----------------------------------------------------

print("\nMATCH DATA")
print("-" * 65)
print("Total matches:", len(matches_df))
print("Columns:", len(matches_df.columns))

print("\nDELIVERY DATA")
print("-" * 65)
print("Total deliveries:", len(deliveries_df))
print("Columns:", len(deliveries_df.columns))

print("\nOUTPUT FILES")
print("-" * 65)
print(matches_path)
print(deliveries_path)

print("\nIPL DATA CONSOLIDATION COMPLETED!")
