
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
GRAPH_DIR = BASE_DIR / "Graphs"

GRAPH_DIR.mkdir(exist_ok=True)

# Load Standard scenario
df = pd.read_csv(CSV_DIR / "Standard.csv")

# Select only dispensing stages
dispensing_stages = [
    "Stage3_Dispense1",
    "Stage3_Dispense2",
    "Stage3_Dispense3",
    "Stage3_Dispense4"
]

dispense = df[df["Stage"].isin(dispensing_stages)].copy()

# Display number of selected records
print("DISPENSING TRAJECTORY ANALYSIS")
print("--------------------------------")
print("Number of dispensing records:", len(dispense))
print("Dispensing stages:")
print(dispense["Stage"].value_counts().to_string())

# Plot 2D TCP trajectory
plt.figure(figsize=(9, 7))

for stage in dispensing_stages:
    data = dispense[dispense["Stage"] == stage]

    plt.plot(
        data["TCP_X_mm"],
        data["TCP_Y_mm"],
        label=stage
    )

plt.title("TCP Dispensing Trajectory - Standard Scenario")
plt.xlabel("TCP X Position (mm)")
plt.ylabel("TCP Y Position (mm)")
plt.legend()
plt.grid(True)
plt.axis("equal")
plt.tight_layout()

# Save graph
output_path = GRAPH_DIR / "03_Standard_Dispensing_Trajectory.png"
plt.savefig(output_path, dpi=300)

plt.show()

print("\nGraph saved successfully:")
print(output_path)
