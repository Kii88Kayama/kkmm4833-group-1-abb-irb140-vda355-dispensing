
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT FOLDER
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_DIR = BASE_DIR / "CSV_Data"
RESULT_DIR = BASE_DIR / "Results_Tables"

RESULT_DIR.mkdir(exist_ok=True)

# ==========================================
# 2. SCENARIO FILES
# ==========================================

files = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

results = []

# ==========================================
# 3. DISPENSING DURATION ANALYSIS
# ==========================================

for scenario, filename in files.items():

    print("\n====================================")
    print("SCENARIO:", scenario)
    print("====================================")

    df = pd.read_csv(CSV_DIR / filename)

    # Select the four dispensing stages
    dispensing = df[
        df["Stage"].astype(str).str.startswith(
            "Stage3_Dispense"
        )
    ].copy()

    # Calculate first and last dispensing timestamps
    for module_id, group in dispensing.groupby("Module_ID"):

        start_time = group["Time_s"].min()
        end_time = group["Time_s"].max()

        duration = end_time - start_time

        result = {
            "Scenario": scenario,
            "Module_ID": module_id,
            "Dispensing_Start_s": start_time,
            "Dispensing_End_s": end_time,
            "Dispensing_Duration_s": duration
        }

        results.append(result)

        print(
            f"Module {module_id}: "
            f"{duration:.2f} seconds"
        )

# ==========================================
# 4. SUMMARY
# ==========================================

summary = pd.DataFrame(results)

print("\n====================================")
print("SCENARIO SUMMARY")
print("====================================")

scenario_summary = summary.groupby("Scenario")[
    "Dispensing_Duration_s"
].agg(["count", "mean", "min", "max"])

scenario_summary = scenario_summary.rename(
    columns={
        "count": "Modules_Recorded",
        "mean": "Average_Duration_s",
        "min": "Minimum_Duration_s",
        "max": "Maximum_Duration_s"
    }
)

print(scenario_summary.round(3))

# ==========================================
# 5. SAVE RESULTS
# ==========================================

detail_path = (
    RESULT_DIR /
    "12_Dispensing_Cycle_Details.csv"
)

summary_path = (
    RESULT_DIR /
    "12_Dispensing_Cycle_Summary.csv"
)

summary.to_csv(detail_path, index=False)
scenario_summary.to_csv(summary_path)

print("\nFiles saved:")
print(detail_path)
print(summary_path)

print("\nDISPENSING CYCLE ANALYSIS COMPLETED")
