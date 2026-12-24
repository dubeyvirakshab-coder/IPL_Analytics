
import pandas as pd
import matplotlib.pyplot as plt
import os

print("=" * 65)
print("             IPL POWERPLAY AND DEATH OVERS ANALYSIS")
print("=" * 65)

 

deliveries = pd.read_csv(
    "Dataset/processed/deliveries.csv",
    low_memory=False
)

print("\nDataset loaded successfully!")
 
numeric_columns = [
    "actual_delivery",
    "runs_off_bat",
    "extras",
    "wides",
    "noballs"
]

for column in numeric_columns:
    deliveries[column] = pd.to_numeric(
        deliveries[column],
        errors="coerce"
    ).fillna(0)

# Analyze regular innings only
deliveries = deliveries[
    deliveries["innings"].isin([1, 2])
].copy()

# Identify over number
deliveries["Over_Number"] = (
    deliveries["actual_delivery"].astype(int)
)

# Keep standard 20-over match deliveries
deliveries = deliveries[
    deliveries["Over_Number"].between(0, 19)
].copy()

# Calculate total runs
deliveries["Total_Runs"] = (
    deliveries["runs_off_bat"] + deliveries["extras"]
)

# Create unique innings identifier
deliveries["Innings_ID"] = (
    deliveries["match_id"].astype(str)
    + "_"
    + deliveries["innings"].astype(str)
)

# --------------------------------------------------
# 3. CORRECT WICKET CALCULATION
# --------------------------------------------------

deliveries["wicket_type"] = (
    deliveries["wicket_type"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# Retired hurt is not a wicket lost.
# Retired out and other dismissals count.
deliveries["Wickets"] = (
    deliveries["wicket_type"].notna()
    & (deliveries["wicket_type"] != "retired hurt")
).astype(int)
 

deliveries["Legal_Ball"] = (
    (deliveries["wides"] == 0)
    & (deliveries["noballs"] == 0)
).astype(int)
 

def identify_phase(over):

    if 0 <= over <= 5:
        return "Powerplay"

    elif 6 <= over <= 14:
        return "Middle Overs"

    elif 15 <= over <= 19:
        return "Death Overs"

    return None


deliveries["Phase"] = deliveries["Over_Number"].apply(
    identify_phase
)
 
phase_analysis = (
    deliveries.groupby("Phase")
    .agg(
        Total_Runs=("Total_Runs", "sum"),
        Total_Wickets=("Wickets", "sum"),
        Legal_Balls=("Legal_Ball", "sum"),
        Innings_Represented=("Innings_ID", "nunique")
    )
)

phase_order = [
    "Powerplay",
    "Middle Overs",
    "Death Overs"
]

phase_analysis = phase_analysis.reindex(phase_order)

# Calculate run rate
phase_analysis["Run_Rate"] = (
    phase_analysis["Total_Runs"]
    / phase_analysis["Legal_Balls"] * 6
)

print("\n1. OVERALL PHASE-WISE PERFORMANCE")
print("-" * 65)
print(phase_analysis.round(2))
 

print("\n2. RUNS SCORED IN EACH PHASE")
print("-" * 65)

for phase in phase_order:
    runs = phase_analysis.loc[phase, "Total_Runs"]
    print(f"{phase}: {int(runs)} runs")
 
print("\n3. WICKETS LOST IN EACH PHASE")
print("-" * 65)

for phase in phase_order:
    wickets = phase_analysis.loc[phase, "Total_Wickets"]
    print(f"{phase}: {int(wickets)} wickets")
 

highest_run_rate = phase_analysis["Run_Rate"].idxmax()

print("\n4. HIGHEST SCORING PHASE")
print("-" * 65)
print("Phase:", highest_run_rate)

print(
    "Run Rate:",
    round(
        phase_analysis.loc[highest_run_rate, "Run_Rate"],
        2
    )
)
 

os.makedirs("Reports", exist_ok=True)

charts = [
    ("Total_Runs", "IPL Runs by Match Phase",
     "Total Runs", "phase_wise_runs.png"),

    ("Total_Wickets", "IPL Wickets by Match Phase",
     "Wickets Lost", "phase_wise_wickets.png"),

    ("Run_Rate", "IPL Run Rate by Match Phase",
     "Run Rate", "phase_wise_run_rate.png")
]

for column, title, ylabel, filename in charts:

    plt.figure(figsize=(9, 5))

    phase_analysis[column].plot(kind="bar")

    plt.title(title)
    plt.xlabel("Match Phase")
    plt.ylabel(ylabel)
    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(f"Reports/{filename}")
    plt.show()

# --------------------------------------------------
# 11. COMPLETION
# --------------------------------------------------

print("\n" + "=" * 65)
print("          PHASE ANALYSIS COMPLETED")
print("=" * 65)
