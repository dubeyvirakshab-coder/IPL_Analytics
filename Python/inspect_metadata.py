
import pandas as pd

matches = pd.read_csv(
    "Dataset/processed/matches.csv",
    low_memory=False
)

print("=" * 60)
print("          MATCH METADATA INSPECTION")
print("=" * 60)

print("\n1. TEAMS COLUMN SAMPLES")

for value in matches["teams"].dropna().head(10):
    print(repr(value))

print("\n2. REGISTRY COLUMN SAMPLES")

for value in matches["registry"].dropna().head(20):
    print(repr(value))

print("\n3. UNIQUE REGISTRY VALUES")

print(
    matches["registry"]
    .dropna()
    .astype(str)
    .value_counts()
    .head(20)
)

print("\n4. MISSING VALUES")

print("Teams missing:", matches["teams"].isna().sum())
print("Registry missing:", matches["registry"].isna().sum())

print("\nInspection completed!")
