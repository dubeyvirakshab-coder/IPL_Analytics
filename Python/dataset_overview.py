
import csv
from pathlib import Path
from collections import Counter

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw dataset directory
DATA_DIR = BASE_DIR / "Dataset" / "raw" / "ipl_male_csv2"

# Find metadata files
info_files = sorted(DATA_DIR.glob("*_info.csv"))

seasons = Counter()
match_ids = []

print("=" * 60)
print("             IPL COMPLETE DATASET OVERVIEW")
print("=" * 60)

for file_path in info_files:

    metadata = {}

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.reader(file)

        for row in reader:

            if len(row) >= 3 and row[0] == "info":

                key = row[1]
                value = row[2]

                if key not in metadata:
                    metadata[key] = value

    season = metadata.get("season", "Unknown")
    match_id = metadata.get("match_id", file_path.stem.replace("_info", ""))

    seasons[season] += 1
    match_ids.append(match_id)

# Count delivery files
delivery_files = [
    file for file in DATA_DIR.glob("*.csv")
    if not file.name.endswith("_info.csv")
]

print("\nTOTAL MATCHES:", len(info_files))
print("TOTAL DELIVERY FILES:", len(delivery_files))

print("\nSEASON-WISE MATCH DISTRIBUTION")
print("-" * 60)

for season, count in sorted(seasons.items()):
    print(f"{season}: {count} matches")

print("\nDUPLICATE MATCH IDs")
print("-" * 60)

duplicates = [
    match_id for match_id, count in Counter(match_ids).items()
    if count > 1
]

print(duplicates if duplicates else "No duplicate match IDs found.")

print("\nDATASET INSPECTION COMPLETED!")
