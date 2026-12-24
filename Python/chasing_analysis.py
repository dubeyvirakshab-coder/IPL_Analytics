
import pandas as pd
import matplotlib.pyplot as plt

print("=" * 65)
print("          IPL CHASING VS DEFENDING ANALYSIS")
print("=" * 65)

# 1. Load datasets

matches = pd.read_csv(
    "Dataset/processed/matches.csv",
    low_memory=False
)

deliveries = pd.read_csv(
    "Dataset/processed/deliveries.csv",
    low_memory=False
)

print("\nDatasets loaded successfully!")

 

first_innings = (
    deliveries[deliveries["innings"] == 1]
    .sort_values(["match_id", "actual_delivery"])
    .groupby("match_id")
    .first()
    .reset_index()
)

first_innings = first_innings[
    ["match_id", "batting_team"]
].rename(
    columns={"batting_team": "Batting First"}
)

 

analysis = matches.merge(
    first_innings,
    on="match_id",
    how="inner"
)

analysis = analysis.dropna(
    subset=["winner", "Batting First"]
)

analysis["Batting Second"] = analysis.apply(
    lambda row: (
        row["teams"]
        if row["winner"] == row["Batting First"]
        else row["winner"]
    ),
    axis=1
)


# 4. Determine winning strategy

analysis["Winning Strategy"] = analysis.apply(
    lambda row: (
        "Batting First"
        if row["winner"] == row["Batting First"]
        else "Batting Second"
    ),
    axis=1
)

strategy_counts = (
    analysis["Winning Strategy"]
    .value_counts()
)

print("\n1. MATCHES WON BY BATTING STRATEGY")
print("-" * 65)

print(strategy_counts.to_string())


# 5. Calculate winning percentages

total_matches = len(analysis)

strategy_percentage = (
    strategy_counts / total_matches * 100
).round(2)

print("\n2. WINNING PERCENTAGES")
print("-" * 65)

print(strategy_percentage.to_string())


# 6. Analyse wins by runs and wickets

print("\n3. WINS BY RUNS VS WICKETS")
print("-" * 65)

print(
    analysis[
        ["winner_runs", "winner_wickets"]
    ].notna().sum()
)


# 7. Plot strategy comparison

plt.figure(figsize=(9, 6))

strategy_counts.plot(
    kind="bar",
    edgecolor="black"
)

plt.title(
    "IPL: Batting First vs Batting Second Wins",
    fontsize=15
)

plt.xlabel("Winning Strategy")
plt.ylabel("Number of Matches")

plt.xticks(rotation=0)
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/chasing_vs_defending.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("       CHASING VS DEFENDING ANALYSIS COMPLETED")
print("=" * 65)
