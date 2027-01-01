
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "CSV_Data"
GRAPH_DIR = BASE_DIR / "Graphs"
RESULT_DIR = BASE_DIR / "Results_Tables"

GRAPH_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

# Load Standard scenario
df = pd.read_csv(DATA_DIR / "Standard.csv")

# Select dispensing stages only
dispensing_stages = [
    "Stage3_Dispense1",
    "Stage3_Dispense2",
    "Stage3_Dispense3",
    "Stage3_Dispense4"
]

dispense_df = df[df["Stage"].isin(dispensing_stages)].copy()

# Joint columns
joint_columns = [
    "Joint1_deg",
    "Joint2_deg",
    "Joint3_deg",
    "Joint4_deg",
    "Joint5_deg",
    "Joint6_deg"
]

# Calculate joint movement statistics
summary = []

for joint in joint_columns:
    summary.append({
        "Joint": joint,
        "Minimum (deg)": dispense_df[joint].min(),
        "Maximum (deg)": dispense_df[joint].max(),
        "Range (deg)": dispense_df[joint].max() - dispense_df[joint].min(),
        "Average (deg)": dispense_df[joint].mean(),
        "Standard Deviation (deg)": dispense_df[joint].std()
    })

summary_df = pd.DataFrame(summary)

print("\nJOINT MOVEMENT ANALYSIS - STANDARD SCENARIO")
print("=" * 75)
print(f"Total dispensing records: {len(dispense_df)}")
print(summary_df.to_string(index=False))

# Save results
summary_df.to_csv(
    RESULT_DIR / "09_Joint_Movement_Summary.csv",
    index=False
)

# Plot all six joint positions
plt.figure(figsize=(12, 7))

for joint in joint_columns:
    plt.plot(
        dispense_df["Time_s"],
        dispense_df[joint],
        label=joint.replace("_deg", "")
    )

plt.title("ABB IRB 140 - Joint Movement During Dispensing")
plt.xlabel("Simulation Time (s)")
plt.ylabel("Joint Position (degrees)")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(GRAPH_DIR / "09_Standard_Joint_Movement.png", dpi=300)
plt.show()

print("\nGraph and summary table saved successfully.")
