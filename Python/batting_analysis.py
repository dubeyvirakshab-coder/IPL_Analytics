
import pandas as pd
import matplotlib.pyplot as plt
 
print("=" * 65)
print("             IPL BATTING PERFORMANCE ANALYSIS")
print("=" * 65)
 

deliveries = pd.read_csv(
    "Dataset/processed/deliveries.csv",
    low_memory=False
)

print("\nDataset loaded successfully!")
print("Total deliveries:", len(deliveries))


# 2. Total runs scored by each batsman

batsman_runs = (
    deliveries.groupby("striker")["runs_off_bat"]
    .sum()
    .sort_values(ascending=False)
)


# 3. Number of innings played by each batsman

batsman_innings = (
    deliveries.groupby("striker")["match_id"]
    .nunique()
)
 

dismissals = (
    deliveries[
        deliveries["player_dismissed"].notna()
    ]
    .groupby("player_dismissed")
    .size()
)

 

batting_average = (
    batsman_runs / dismissals
).round(2)


balls_faced = (
    deliveries[deliveries["wides"].isna()]
    .groupby("striker")
    .size()
)


# 7. Calculate strike rate

strike_rate = (
    batsman_runs / balls_faced * 100
).round(2)


# 8. Calculate fours and sixes

fours = (
    deliveries[deliveries["runs_off_bat"] == 4]
    .groupby("striker")
    .size()
)

sixes = (
    deliveries[deliveries["runs_off_bat"] == 6]
    .groupby("striker")
    .size()
)


# 9. Combine batting statistics

batting_analysis = pd.DataFrame({
    "Total Runs": batsman_runs,
    "Innings Played": batsman_innings,
    "Dismissals": dismissals,
    "Batting Average": batting_average,
    "Balls Faced": balls_faced,
    "Strike Rate": strike_rate,
    "Fours": fours,
    "Sixes": sixes
}).fillna(0)

batting_analysis = batting_analysis.sort_values(
    by="Total Runs",
    ascending=False
)


# 10. Display top 10 run scorers

print("\n1. TOP 10 RUN SCORERS")
print("-" * 65)

print(
    batting_analysis.head(10).to_string()
)


# 11. Highest individual run scorer

print("\n2. HIGHEST RUN SCORER")
print("-" * 65)

top_batsman = batting_analysis["Total Runs"].idxmax()

print("Player:", top_batsman)

print(
    "Total Runs:",
    batting_analysis.loc[top_batsman, "Total Runs"]
)


# 12. Top 10 batting average

print("\n3. TOP 10 BATTING AVERAGES")
print("-" * 65)

print(
    batting_analysis[
        batting_analysis["Dismissals"] > 0
    ]
    .sort_values(
        by="Batting Average",
        ascending=False
    )
    .head(10)[["Total Runs", "Dismissals", "Batting Average"]]
    .to_string()
)


# 13. Top 10 strike rates

print("\n4. TOP 10 STRIKE RATES")
print("-" * 65)

print(
    batting_analysis[
        batting_analysis["Balls Faced"] >= 100
    ]
    .sort_values(
        by="Strike Rate",
        ascending=False
    )
    .head(10)[["Total Runs", "Balls Faced", "Strike Rate"]]
    .to_string()
)


# 14. Top 10 boundary hitters

print("\n5. TOP 10 SIX HITTERS")
print("-" * 65)

print(
    batting_analysis.sort_values(
        by="Sixes",
        ascending=False
    ).head(10)[["Total Runs", "Sixes"]].to_string()
)


# 15. Plot top 10 run scorers

top_10 = batting_analysis.head(10)

plt.figure(figsize=(13, 7))

top_10["Total Runs"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Top 10 IPL Run Scorers", fontsize=16)
plt.xlabel("Total Runs")
plt.ylabel("Batsman")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/top_10_run_scorers.png",
    dpi=300
)

plt.show()


# 16. Plot top 10 six hitters

top_six = batting_analysis.sort_values(
    by="Sixes",
    ascending=False
).head(10)

plt.figure(figsize=(13, 7))

top_six["Sixes"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Top 10 IPL Six Hitters", fontsize=16)
plt.xlabel("Total Sixes")
plt.ylabel("Batsman")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/top_10_six_hitters.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("          BATTING ANALYSIS COMPLETED")
print("=" * 65)
