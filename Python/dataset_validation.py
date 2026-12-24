
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset" / "processed"

matches_path = DATA_DIR / "matches.csv"
deliveries_path = DATA_DIR / "deliveries.csv"

print("=" * 65)
print("          CONSOLIDATED DATASET VALIDATION")
print("=" * 65)

# Load processed datasets
matches = pd.read_csv(matches_path)
deliveries = pd.read_csv(
    deliveries_path,
    low_memory=False,
    dtype={
        "season": "string",
        "fielder_1": "string",
        "fielder_2": "string",
        "fielder_3": "string"
    }
)

# 1. Basic information
print("\n1. DATASET SHAPES")
print("-" * 65)
print("Matches:", matches.shape)
print("Deliveries:", deliveries.shape)

# 2. Duplicate match IDs
print("\n2. DUPLICATE MATCH IDs")
print("-" * 65)
print("Duplicate matches:", matches["match_id"].duplicated().sum())

# 3. Check match ID relationship
match_ids = set(matches["match_id"].astype(str))
delivery_ids = set(deliveries["match_id"].astype(str))

print("\n3. MATCH ID RELATIONSHIP")
print("-" * 65)
print("Unique match IDs:", len(match_ids))
print("Unique delivery match IDs:", len(delivery_ids))
print("Matches without deliveries:", len(match_ids - delivery_ids))
print("Deliveries without metadata:", len(delivery_ids - match_ids))

# 4. Season distribution
print("\n4. SEASON DISTRIBUTION")
print("-" * 65)

print(matches["season"].value_counts().sort_index())

# 5. Check for 2026 data
print("\n5. SEASON FILTER CHECK")
print("-" * 65)

print("2026 in matches:",
      (matches["season"].astype(str) == "2026").any())

print("2026 in deliveries:",
      (deliveries["season"].astype(str) == "2026").any())

# 6. Detailed missing value analysis

print("\n6. MISSING VALUE ANALYSIS")
print("-" * 65)

print("\nMATCHES DATASET")
matches_missing = matches.isnull().sum()
matches_missing = matches_missing[matches_missing > 0]

print(matches_missing.sort_values(ascending=False))

print("\nDELIVERIES DATASET")
deliveries_missing = deliveries.isnull().sum()
deliveries_missing = deliveries_missing[deliveries_missing > 0]

print(deliveries_missing.sort_values(ascending=False))

print("\nMISSING VALUE PERCENTAGES")
print("\nMatches:")
print((matches.isnull().mean() * 100).round(2))

print("\nDeliveries:")
print((deliveries.isnull().mean() * 100).round(2))