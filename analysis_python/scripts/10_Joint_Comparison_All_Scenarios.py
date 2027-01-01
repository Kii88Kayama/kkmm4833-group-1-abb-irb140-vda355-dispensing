
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================================
# 1. PROJECT FOLDER
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_DIR = BASE_DIR / "CSV_Data"
RESULT_DIR = BASE_DIR / "Results_Tables"
GRAPH_DIR = BASE_DIR / "Graphs"

RESULT_DIR.mkdir(exist_ok=True)
GRAPH_DIR.mkdir(exist_ok=True)

# =====================================================
# 2. SCENARIO FILES
# =====================================================

files = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

joints = [
    "Joint1_deg",
    "Joint2_deg",
    "Joint3_deg",
    "Joint4_deg",
    "Joint5_deg",
    "Joint6_deg"
]

all_results = []

# =====================================================
# 3. ANALYSE EACH SCENARIO
# =====================================================

for scenario, filename in files.items():

    file_path = CSV_DIR / filename

    print("\n======================================")
    print("SCENARIO:", scenario)
    print("======================================")

    if not file_path.exists():
        print("ERROR: File not found:", file_path)
        continue

    df = pd.read_csv(file_path)

    # Select dispensing stages only
    dispensing = df[
        df["Stage"].astype(str).str.startswith("Stage3_Dispense")
    ].copy()

    if dispensing.empty:
        print("WARNING: No dispensing records found.")
        continue

    print("Dispensing records:", len(dispensing))

    # Calculate joint movement statistics
    for joint in joints:

        values = pd.to_numeric(
            dispensing[joint],
            errors="coerce"
        ).dropna()

        result = {
            "Scenario": scenario,
            "Joint": joint,
            "Records": len(values),
            "Minimum_deg": values.min(),
            "Maximum_deg": values.max(),
            "Range_deg": values.max() - values.min(),
            "Mean_deg": values.mean(),
            "Standard_Deviation_deg": values.std()
        }

        all_results.append(result)

        print(
            f"{joint}: "
            f"Min = {values.min():.3f}°, "
            f"Max = {values.max():.3f}°, "
            f"Range = {values.max() - values.min():.3f}°"
        )

# =====================================================
# 4. SAVE COMPARISON TABLE
# =====================================================

summary = pd.DataFrame(all_results)

output_csv = RESULT_DIR / "10_Joint_Comparison_All_Scenarios.csv"

summary.to_csv(output_csv, index=False)

print("\nComparison table saved:")
print(output_csv)

# =====================================================
# 5. PLOT JOINT RANGE COMPARISON
# =====================================================

if not summary.empty:

    pivot = summary.pivot(
        index="Joint",
        columns="Scenario",
        values="Range_deg"
    )

    # Keep scenario order consistent
    scenario_order = [
        "Standard",
        "Irregular",
        "Abnormal Small",
        "Abnormal Large"
    ]

    pivot = pivot.reindex(columns=scenario_order)

    ax = pivot.plot(
        kind="bar",
        figsize=(12, 6),
        width=0.8
    )

    ax.set_title(
        "Joint Angular Range Comparison Across Four Scenarios"
    )

    ax.set_xlabel("Robot Joint")
    ax.set_ylabel("Angular Range (degrees)")
    ax.set_xticklabels(
        [j.replace("_deg", "") for j in pivot.index],
        rotation=0
    )

    ax.legend(title="Scenario")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()

    graph_path = GRAPH_DIR / "10_Joint_Range_Comparison.png"

    plt.savefig(graph_path, dpi=300)
    plt.show()

    print("\nGraph saved:")
    print(graph_path)

print("\n======================================")
print("JOINT COMPARISON ANALYSIS COMPLETED")
print("======================================")
