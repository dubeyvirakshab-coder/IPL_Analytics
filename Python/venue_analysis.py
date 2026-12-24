
import pandas as pd
import matplotlib.pyplot as plt
 

print("=" * 65)
print("                 IPL VENUE ANALYSIS")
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


# 2. Normalize known venue aliases

venue_mapping = {
    "M Chinnaswamy Stadium, Bangalore":
        "M Chinnaswamy Stadium, Bengaluru"
}

matches["venue"] = matches["venue"].replace(venue_mapping)
deliveries["venue"] = deliveries["venue"].replace(venue_mapping)


# 3. Matches hosted by each venue

venue_matches = matches["venue"].dropna().value_counts()

print("\n1. TOP 10 VENUES BY MATCHES HOSTED")
print("-" * 65)

print(venue_matches.head(10).to_string())


# 4. Most frequently used venue

print("\n2. MOST FREQUENTLY USED VENUE")
print("-" * 65)

print("Venue:", venue_matches.idxmax())
print("Matches:", venue_matches.max())


# 5. Calculate first innings scores

first_innings = deliveries[
    deliveries["innings"] == 1
].copy()

first_innings_scores = (
    first_innings.groupby("match_id")
    .agg(
        First_Innings_Score=("runs_off_bat", "sum"),
        Extras=("extras", "sum"),
        Venue=("venue", "first")
    )
)

first_innings_scores["Total Score"] = (
    first_innings_scores["First_Innings_Score"]
    + first_innings_scores["Extras"]
)


# 6. Calculate venue-wise average and match count

venue_score_analysis = (
    first_innings_scores.groupby("Venue")
    .agg(
        Matches=("Total Score", "count"),
        Average_Score=("Total Score", "mean")
    )
)

# Require at least 10 matches

venue_score_analysis = venue_score_analysis[
    venue_score_analysis["Matches"] >= 10
]

venue_score_analysis = venue_score_analysis.sort_values(
    by="Average_Score",
    ascending=False
)

venue_score_analysis["Average_Score"] = (
    venue_score_analysis["Average_Score"].round(2)
)

print("\n3. VENUE-WISE AVERAGE FIRST-INNINGS SCORES")
print("-" * 65)

print(venue_score_analysis.head(10).to_string())


# 7. Plot top venues by matches

plt.figure(figsize=(13, 7))

venue_matches.head(10).sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Top 10 IPL Venues by Matches Hosted", fontsize=16)
plt.xlabel("Number of Matches")
plt.ylabel("Venue")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/top_10_venues.png",
    dpi=300
)

plt.show()


# 8. Plot average first innings score

top_average = venue_score_analysis.head(10)

plt.figure(figsize=(13, 7))

top_average["Average_Score"].sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title(
    "Top 10 Venues by Average First-Innings Score",
    fontsize=16
)

plt.xlabel("Average First-Innings Score")
plt.ylabel("Venue")

plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()

plt.savefig(
    "Reports/venue_average_score.png",
    dpi=300
)

plt.show()


print("\n" + "=" * 65)
print("              VENUE ANALYSIS COMPLETED")
print("=" * 65)
