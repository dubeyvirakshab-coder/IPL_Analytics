
import pandas as pd
import matplotlib.pyplot as plt
import ast
 

print("=" * 65)
print("          IPL TEAM PERFORMANCE ANALYSIS")
print("=" * 65)

# 1. Load dataset

matches = pd.read_csv(
    "Dataset/processed/matches.csv",
    low_memory=False
)

print("\nDataset loaded successfully!")
print("Total matches:", len(matches))


# 2. Function to extract team names correctly

def parse_teams(value):

    if pd.isna(value):
        return []

    try:
        teams = ast.literal_eval(str(value))

        if isinstance(teams, (list, tuple)):
            return [
                str(team).strip()
                for team in teams
                if str(team).strip()
            ]

    except (ValueError, SyntaxError):
        pass

    return []

# Normalize historical franchise names

def normalize_team_name(team):

    team_mapping = {
        "Kings XI Punjab": "Punjab Kings",
        "Delhi Daredevils": "Delhi Capitals",
        "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
        "Rising Pune Supergiants": "Rising Pune Supergiant"
    }

    return team_mapping.get(team, team)


# 3. Calculate matches played

team_matches = {}

for _, row in matches.iterrows():

    teams = parse_teams(row["teams"])

    for team in teams:

        team = normalize_team_name(team)

        team_matches[team] = (
            team_matches.get(team, 0) + 1
        )


matches_played = pd.Series(
    team_matches,
    name="Matches Played"
)


# 4. Calculate matches won
team_wins = (
    matches["winner"]
    .dropna()
    .astype(str)
    .str.strip()
    .apply(normalize_team_name)
    .value_counts()
)

team_wins.name = "Matches Won"


# 5. Combine team statistics

team_analysis = pd.concat(
    [matches_played, team_wins],
    axis=1
).fillna(0)

team_analysis["Matches Played"] = (
    team_analysis["Matches Played"].astype(int)
)

team_analysis["Matches Won"] = (
    team_analysis["Matches Won"].astype(int)
)


# 6. Calculate winning percentage safely

team_analysis["Winning Percentage"] = (
    team_analysis["Matches Won"]
    .div(team_analysis["Matches Played"])
    .mul(100)
    .round(2)
)

team_analysis = team_analysis.sort_values(
    by="Matches Won",
    ascending=False
)


# 7. Display results

print("\n1. TEAM PERFORMANCE TABLE")
print("-" * 65)

print(team_analysis.to_string())


# 8. Most successful team

print("\n2. MOST MATCHES WON")
print("-" * 65)

most_successful = team_analysis["Matches Won"].idxmax()

print("Team:", most_successful)
print(
    "Total Wins:",
    team_analysis.loc[most_successful, "Matches Won"]
)


# 9. Highest winning percentage

print("\n3. HIGHEST WINNING PERCENTAGE")
print("-" * 65)

eligible_teams = team_analysis[
    team_analysis["Matches Played"] > 0
]

highest_percentage = (
    eligible_teams["Winning Percentage"].idxmax()
)

print("Team:", highest_percentage)

print(
    "Winning Percentage:",
    eligible_teams.loc[
        highest_percentage,
        "Winning Percentage"
    ],
    "%"
)


# 10. Matches won chart

plt.figure(figsize=(13, 7))

team_analysis["Matches Won"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("IPL Matches Won by Each Team", fontsize=16)
plt.xlabel("Total Matches Won")
plt.ylabel("Team")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/team_matches_won.png",
    dpi=300
)

plt.show()


# 11. Winning percentage chart

plt.figure(figsize=(13, 7))

team_analysis["Winning Percentage"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("IPL Team Winning Percentage", fontsize=16)
plt.xlabel("Winning Percentage (%)")
plt.ylabel("Team")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/team_winning_percentage.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("          TEAM ANALYSIS COMPLETED")
print("=" * 65)
