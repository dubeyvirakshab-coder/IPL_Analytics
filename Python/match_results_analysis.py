
import pandas as pd
import matplotlib.pyplot as plt
import os

print("=" * 65)
print("                 IPL MATCH RESULTS ANALYSIS")
print("=" * 65)
 

matches = pd.read_csv(
    "Dataset/processed/matches.csv",
    low_memory=False
)

print("\nDataset loaded successfully!")
 

team_mapping = {
    "Kings XI Punjab": "Punjab Kings",
    "Delhi Daredevils": "Delhi Capitals",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant"
}

matches["winner"] = matches["winner"].replace(team_mapping)
 

valid_matches = matches[
    matches["winner"].notna()
].copy()

valid_matches = valid_matches[
    valid_matches["winner"].astype(str).str.strip() != ""
]
 

team_wins = valid_matches["winner"].value_counts()

print("\n1. TOP 10 TEAMS BY MATCH WINS")
print("-" * 65)
print(team_wins.head(10))
 

valid_matches["winner_runs"] = pd.to_numeric(
    valid_matches["winner_runs"],
    errors="coerce"
)

valid_matches["winner_wickets"] = pd.to_numeric(
    valid_matches["winner_wickets"],
    errors="coerce"
)

wins_by_runs = valid_matches[
    valid_matches["winner_runs"].notna()
    & (valid_matches["winner_runs"] > 0)
]

wins_by_wickets = valid_matches[
    valid_matches["winner_wickets"].notna()
    & (valid_matches["winner_wickets"] > 0)
]

unclassified_wins = valid_matches[
    ~valid_matches.index.isin(wins_by_runs.index)
    & ~valid_matches.index.isin(wins_by_wickets.index)
]

print("\n2. MATCH VICTORY TYPES")
print("-" * 65)
print("Wins by Runs:", len(wins_by_runs))
print("Wins by Wickets:", len(wins_by_wickets))
print("Other / Unclassified Wins:", len(unclassified_wins))

# --------------------------------------------------
# 6. TIED AND NO-RESULT MATCHES
# --------------------------------------------------

outcome = matches["outcome"].astype("string").str.strip().str.lower()

ties = matches[outcome == "tie"]
no_results = matches[outcome == "no result"]

print("\n3. TIED AND NO-RESULT MATCHES")
print("-" * 65)
print("Tied Matches:", len(ties))
print("No Result Matches:", len(no_results))
 

print("\n4. TEAM-WISE WIN DISTRIBUTION")
print("-" * 65)

for team, wins in team_wins.items():
    print(f"{team}: {wins} wins")
 

os.makedirs("Reports", exist_ok=True)

plt.figure(figsize=(12, 6))

team_wins.head(10).sort_values().plot(
    kind="barh",
    title="Top 10 IPL Teams by Total Match Wins"
)

plt.xlabel("Matches Won")
plt.ylabel("Team")
plt.tight_layout()

plt.savefig("Reports/top_10_team_wins.png")
plt.show()
 

victory_types = pd.Series({
    "Wins by Runs": len(wins_by_runs),
    "Wins by Wickets": len(wins_by_wickets),
    "Other / Unclassified": len(unclassified_wins)
})

plt.figure(figsize=(8, 6))

victory_types.plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)

plt.title("IPL Match Victory Types")
plt.ylabel("")
plt.tight_layout()

plt.savefig("Reports/match_victory_types.png")
plt.show()
 

plt.figure(figsize=(13, 7))

team_wins.sort_values().plot(
    kind="barh",
    title="IPL Team-Wise Match Wins"
)

plt.xlabel("Total Wins")
plt.ylabel("Team")
plt.tight_layout()

plt.savefig("Reports/team_wise_wins.png")
plt.show()
 
print("\n" + "=" * 65)
print("             MATCH RESULTS ANALYSIS COMPLETED")
print("=" * 65)
