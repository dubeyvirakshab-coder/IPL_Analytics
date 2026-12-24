
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================================
# IPL SEASON-WISE MATCH ANALYSIS
# ==========================================================

print("=" * 65)
print("          IPL SEASON-WISE MATCH ANALYSIS")
print("=" * 65)

# 1. Load matches dataset

matches_path = "Dataset/processed/matches.csv"

matches = pd.read_csv(
    matches_path,
    low_memory=False
)

print("\nDataset loaded successfully!")
print("Total matches:", len(matches))


# 2. Matches played in each season

print("\n1. MATCHES PLAYED PER SEASON")
print("-" * 65)

season_matches = (
    matches.groupby("season")["match_id"]
    .nunique()
    .sort_index()
)

print(season_matches)


# 3. Number of teams participating in each season

print("\n2. NUMBER OF TEAMS PER SEASON")
print("-" * 65)

team_records = []

for season, group in matches.groupby("season", sort=True):

    teams = set()

    for team_pair in group["teams"].dropna():
        for team in str(team_pair).split(","):
            teams.add(team.strip())

    team_records.append({
        "season": season,
        "total_teams": len(teams)
    })

season_teams = pd.DataFrame(team_records)

print(season_teams.to_string(index=False))


# 4. Highest and lowest match seasons

print("\n3. SEASON WITH MOST MATCHES")
print("-" * 65)

highest_season = season_matches.idxmax()
highest_count = season_matches.max()

print("Season:", highest_season)
print("Matches:", highest_count)


print("\n4. SEASON WITH FEWEST MATCHES")
print("-" * 65)

lowest_season = season_matches.idxmin()
lowest_count = season_matches.min()

print("Season:", lowest_season)
print("Matches:", lowest_count)


# 5. Plot season-wise matches

plt.figure(figsize=(14, 6))

season_matches.plot(
    kind="bar",
    edgecolor="black"
)

plt.title(
    "Total IPL Matches Played Per Season",
    fontsize=16
)

plt.xlabel("IPL Season")
plt.ylabel("Number of Matches")

plt.xticks(rotation=45)
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/season_wise_matches.png",
    dpi=300
)

plt.show()

print("\nChart saved successfully!")
print("Location: Reports/season_wise_matches.png")

print("\n" + "=" * 65)
print("          SEASON ANALYSIS COMPLETED")
print("=" * 65)
