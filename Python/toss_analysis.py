
import pandas as pd
import matplotlib.pyplot as plt

print("=" * 65)
print("                IPL TOSS IMPACT ANALYSIS")
print("=" * 65)

# 1. Load matches dataset

matches = pd.read_csv(
    "Dataset/processed/matches.csv",
    low_memory=False
)

print("\nDataset loaded successfully!")




toss_data = matches.dropna(
    subset=["toss_winner", "winner", "toss_decision"]
).copy()

print("Valid matches for toss analysis:", len(toss_data))


# 3. Calculate toss wins by each team

print("\n1. TOSS WINS BY TEAM")
print("-" * 65)

toss_wins = toss_data["toss_winner"].value_counts()

print(toss_wins.to_string())


# 4. Calculate how often toss winners won the match

toss_data["Toss Match Result"] = (
    toss_data["toss_winner"] == toss_data["winner"]
)

toss_match_wins = toss_data["Toss Match Result"].sum()

total_matches = len(toss_data)

toss_win_percentage = (
    toss_match_wins / total_matches * 100
)

print("\n2. TOSS WINNERS WHO ALSO WON THE MATCH")
print("-" * 65)

print("Toss winners who won the match:", toss_match_wins)
print("Valid matches:", total_matches)

print(
    "Toss-to-match win percentage:",
    round(toss_win_percentage, 2),
    "%"
)


# 5. Analyse toss decisions

print("\n3. TOSS DECISION DISTRIBUTION")
print("-" * 65)

decision_counts = toss_data["toss_decision"].value_counts()

print(decision_counts.to_string())


# 6. Analyse match results by toss decision

print("\n4. MATCH WINS BY TOSS DECISION")
print("-" * 65)

decision_analysis = (
    toss_data.groupby("toss_decision")
    .agg(
        Total_Matches=("match_id", "count"),
        Toss_Winners_Won=("Toss Match Result", "sum")
    )
)

decision_analysis["Win_Percentage"] = (
    decision_analysis["Toss_Winners_Won"]
    / decision_analysis["Total_Matches"] * 100
).round(2)

print(decision_analysis.to_string())


# 7. Plot toss decision distribution

plt.figure(figsize=(8, 6))

decision_counts.plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)

plt.title("IPL Toss Decision Distribution")
plt.ylabel("")

plt.tight_layout()

plt.savefig(
    "Reports/toss_decision_distribution.png",
    dpi=300
)

plt.show()


# 8. Plot toss winners' match win percentage

plt.figure(figsize=(8, 6))

plt.bar(
    ["Toss Winner Won", "Toss Winner Lost"],
    [
        toss_match_wins,
        total_matches - toss_match_wins
    ],
    edgecolor="black"
)

plt.title("Match Results After Winning the Toss")
plt.ylabel("Number of Matches")

plt.tight_layout()

plt.savefig(
    "Reports/toss_match_results.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("             TOSS ANALYSIS COMPLETED")
print("=" * 65)
