
import pandas as pd
import matplotlib.pyplot as plt


print("=" * 65)
print("             IPL PLAYER PERFORMANCE ANALYSIS")
print("=" * 65)

# 1. Load datasets

deliveries = pd.read_csv(
    "Dataset/processed/deliveries.csv",
    low_memory=False
)

matches = pd.read_csv(
    "Dataset/processed/matches.csv",
    low_memory=False
)

print("\nDatasets loaded successfully!")

 

player_runs = (
    deliveries.groupby("striker")["runs_off_bat"]
    .sum()
)
 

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

player_wickets = (
    bowler_wickets.groupby("bowler")
    .size()
)


# 4. Player of the Match awards

player_awards = (
    matches["player_of_match"]
    .dropna()
    .value_counts()
)


# 5. Combine player statistics

player_analysis = pd.DataFrame({
    "Runs": player_runs,
    "Wickets": player_wickets,
    "Player of Match Awards": player_awards
}).fillna(0)

player_analysis = player_analysis.astype(int)


# 6. Calculate total contributions

player_analysis["Total Contributions"] = (
    player_analysis["Runs"]
    + player_analysis["Wickets"]
)

player_analysis = player_analysis.sort_values(
    by="Total Contributions",
    ascending=False
)


# 7. Top 10 run scorers

print("\n1. TOP 10 RUN SCORERS")
print("-" * 65)

print(
    player_analysis.sort_values(
        by="Runs",
        ascending=False
    ).head(10).to_string()
)


# 8. Top 10 wicket takers

print("\n2. TOP 10 WICKET TAKERS")
print("-" * 65)

print(
    player_analysis.sort_values(
        by="Wickets",
        ascending=False
    ).head(10).to_string()
)


# 9. Most Player of the Match awards

print("\n3. MOST PLAYER OF THE MATCH AWARDS")
print("-" * 65)

print(
    player_analysis.sort_values(
        by="Player of Match Awards",
        ascending=False
    ).head(10).to_string()
)


# 10. Top 10 all-round statistical contributors

print("\n4. TOP 10 TOTAL CONTRIBUTIONS")
print("-" * 65)

print(
    player_analysis.sort_values(
        by="Total Contributions",
        ascending=False
    ).head(10).to_string()
)


# 11. Plot top 10 run scorers

top_runs = player_analysis.sort_values(
    by="Runs",
    ascending=False
).head(10)

plt.figure(figsize=(13, 7))

top_runs["Runs"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Top 10 IPL Players by Runs", fontsize=16)
plt.xlabel("Total Runs")
plt.ylabel("Player")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/top_players_runs.png",
    dpi=300
)

plt.show()


# 12. Plot top 10 wicket takers

top_wickets = player_analysis.sort_values(
    by="Wickets",
    ascending=False
).head(10)

plt.figure(figsize=(13, 7))

top_wickets["Wickets"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Top 10 IPL Players by Wickets", fontsize=16)
plt.xlabel("Total Wickets")
plt.ylabel("Player")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/top_players_wickets.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("          PLAYER ANALYSIS COMPLETED")
print("=" * 65)
