
import pandas as pd
import matplotlib.pyplot as plt


print("=" * 65)
print("             IPL BOWLING PERFORMANCE ANALYSIS")
print("=" * 65)

# 1. Load dataset

deliveries = pd.read_csv(
    "Dataset/processed/deliveries.csv",
    low_memory=False
)

print("\nDataset loaded successfully!")
print("Total deliveries:", len(deliveries))

 

non_bowler_dismissals = [
    "run out",
    "retired hurt",
    "obstructing the field",
    "retired out"
]

bowler_wickets = deliveries[
    deliveries["wicket_type"].notna()
    & ~deliveries["wicket_type"].str.lower().isin(
        non_bowler_dismissals
    )
]


# 3. Calculate wickets per bowler

wickets = (
    bowler_wickets.groupby("bowler")
    .size()
)

 
deliveries["bowler_runs"] = (
    deliveries["runs_off_bat"]
    + deliveries["wides"].fillna(0)
    + deliveries["noballs"].fillna(0)
    + deliveries["penalty"].fillna(0)
)

runs_conceded = (
    deliveries.groupby("bowler")["bowler_runs"]
    .sum()
)


# 5. Calculate legal balls bowled

legal_deliveries = deliveries[
    deliveries["wides"].isna()
    & deliveries["noballs"].isna()
]

balls_bowled = (
    legal_deliveries.groupby("bowler")
    .size()
)


# 6. Calculate overs bowled

overs_bowled = (
    balls_bowled // 6
    + (balls_bowled % 6) / 6
).round(2)


# 7. Calculate bowling economy

economy = (
    runs_conceded / (balls_bowled / 6)
).round(2)


# 8. Calculate bowling average

bowling_average = (
    runs_conceded / wickets
).round(2)


# 9. Calculate bowling strike rate

bowling_strike_rate = (
    balls_bowled / wickets
).round(2)


# 10. Combine bowling statistics

bowling_analysis = pd.DataFrame({
    "Wickets": wickets,
    "Runs Conceded": runs_conceded,
    "Balls Bowled": balls_bowled,
    "Overs Bowled": overs_bowled,
    "Economy": economy,
    "Bowling Average": bowling_average,
    "Bowling Strike Rate": bowling_strike_rate
}).fillna(0)

bowling_analysis = bowling_analysis.sort_values(
    by="Wickets",
    ascending=False
)


# 11. Display top 10 wicket takers

print("\n1. TOP 10 WICKET TAKERS")
print("-" * 65)

print(
    bowling_analysis.head(10).to_string()
)


# 12. Highest wicket taker

print("\n2. HIGHEST WICKET TAKER")
print("-" * 65)

top_bowler = bowling_analysis["Wickets"].idxmax()

print("Bowler:", top_bowler)

print(
    "Total Wickets:",
    bowling_analysis.loc[top_bowler, "Wickets"]
)


# 13. Best economy (minimum 60 legal balls)

print("\n3. BEST BOWLING ECONOMY")
print("-" * 65)

eligible_bowlers = bowling_analysis[
    bowling_analysis["Balls Bowled"] >= 60
]

print(
    eligible_bowlers.sort_values(
        by="Economy"
    ).head(10).to_string()
)


# 14. Plot top 10 wicket takers

top_10 = bowling_analysis.head(10)

plt.figure(figsize=(13, 7))

top_10["Wickets"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Top 10 IPL Wicket Takers", fontsize=16)
plt.xlabel("Total Wickets")
plt.ylabel("Bowler")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/top_10_wicket_takers.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("          BOWLING ANALYSIS COMPLETED")
print("=" * 65)
