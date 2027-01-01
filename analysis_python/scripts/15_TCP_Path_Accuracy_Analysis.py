
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
RESULT_DIR = BASE_DIR / "Results_Tables"
GRAPH_DIR = BASE_DIR / "Graphs"

RESULT_DIR.mkdir(exist_ok=True)
GRAPH_DIR.mkdir(exist_ok=True)

# Target geometry in mm
TARGET_X_WIDTH = 151.0
TARGET_Y_LENGTH = 355.0
TARGET_Z = 250.0

files = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

results = []

for scenario, filename in files.items():

    print("\n========================================")
    print("SCENARIO:", scenario)
    print("========================================")

    df = pd.read_csv(CSV_DIR / filename)

    # Select dispensing records only
    dispensing = df[
        df["Stage"].astype(str).str.startswith("Stage3_Dispense")
    ].copy()

    # Analyse each module separately
    for module_id, group in dispensing.groupby("Module_ID"):

        x_min = group["TCP_X_mm"].min()
        x_max = group["TCP_X_mm"].max()

        y_min = group["TCP_Y_mm"].min()
        y_max = group["TCP_Y_mm"].max()

        z_min = group["TCP_Z_mm"].min()
        z_max = group["TCP_Z_mm"].max()

        # Actual geometric dimensions
        actual_x_width = x_max - x_min
        actual_y_length = y_max - y_min

        # Dimension deviations
        x_error = actual_x_width - TARGET_X_WIDTH
        y_error = actual_y_length - TARGET_Y_LENGTH

        # Z-height accuracy
        z_mean = group["TCP_Z_mm"].mean()
        z_mean_error = z_mean - TARGET_Z

        z_max_abs_error = (
            group["TCP_Z_mm"] - TARGET_Z
        ).abs().max()

        # Three-dimensional bounding-box diagonal
        bbox_diagonal = np.sqrt(
            actual_x_width**2 +
            actual_y_length**2 +
            (z_max - z_min)**2
        )

        results.append({
            "Scenario": scenario,
            "Module_ID": module_id,
            "X_Min_mm": x_min,
            "X_Max_mm": x_max,
            "Actual_X_Width_mm": actual_x_width,
            "X_Dimension_Error_mm": x_error,
            "Y_Min_mm": y_min,
            "Y_Max_mm": y_max,
            "Actual_Y_Length_mm": actual_y_length,
            "Y_Dimension_Error_mm": y_error,
            "Z_Min_mm": z_min,
            "Z_Max_mm": z_max,
            "Z_Mean_mm": z_mean,
            "Z_Mean_Error_mm": z_mean_error,
            "Z_Max_Absolute_Error_mm": z_max_abs_error,
            "Bounding_Box_Diagonal_mm": bbox_diagonal
        })

        print(f"\nModule {module_id}")
        print(f"X width: {actual_x_width:.4f} mm")
        print(f"X dimension deviation: {x_error:.4f} mm")
        print(f"Y length: {actual_y_length:.4f} mm")
        print(f"Y dimension deviation: {y_error:.4f} mm")
        print(f"Mean Z height: {z_mean:.4f} mm")
        print(f"Maximum absolute Z deviation: "
              f"{z_max_abs_error:.6f} mm")

# Convert results into DataFrame
result_df = pd.DataFrame(results)

# Save detailed results
detail_path = RESULT_DIR / "15_TCP_Path_Accuracy_Details.csv"
result_df.to_csv(detail_path, index=False)

# Scenario-level summary
summary = result_df.groupby("Scenario").agg(
    Modules_Analysed=("Module_ID", "count"),
    Mean_X_Width_mm=("Actual_X_Width_mm", "mean"),
    Mean_X_Error_mm=("X_Dimension_Error_mm", "mean"),
    Mean_Y_Length_mm=("Actual_Y_Length_mm", "mean"),
    Mean_Y_Error_mm=("Y_Dimension_Error_mm", "mean"),
    Mean_Z_Height_mm=("Z_Mean_mm", "mean"),
    Maximum_Z_Deviation_mm=("Z_Max_Absolute_Error_mm", "max")
).reset_index()

summary_path = RESULT_DIR / "15_TCP_Path_Accuracy_Summary.csv"
summary.to_csv(summary_path, index=False)

print("\n========================================")
print("TCP PATH ACCURACY SUMMARY")
print("========================================")
print(summary.round(6).to_string(index=False))

# Graph 1: X and Y dimension comparison
x = np.arange(len(summary))
width = 0.35

plt.figure(figsize=(10, 5))
plt.bar(x - width/2, summary["Mean_X_Width_mm"],
        width, label="Actual X width")
plt.bar(x + width/2, summary["Mean_Y_Length_mm"],
        width, label="Actual Y length")

plt.axhline(TARGET_X_WIDTH, linestyle="--",
            label="Target X width (151 mm)")
plt.axhline(TARGET_Y_LENGTH, linestyle=":",
            label="Target Y length (355 mm)")

plt.xticks(x, summary["Scenario"], rotation=15)
plt.ylabel("Dimension (mm)")
plt.title("TCP Dispensing Path Dimension Comparison")
plt.legend()
plt.tight_layout()

graph1 = GRAPH_DIR / "15_TCP_Dimension_Comparison.png"
plt.savefig(graph1, dpi=300)
plt.show()

# Graph 2: Z-height deviation
plt.figure(figsize=(10, 5))

plt.bar(summary["Scenario"],
        summary["Maximum_Z_Deviation_mm"])

plt.ylabel("Maximum Absolute Z Deviation (mm)")
plt.xlabel("Simulation Scenario")
plt.title("TCP Dispensing Height Deviation")
plt.xticks(rotation=15)
plt.tight_layout()

graph2 = GRAPH_DIR / "15_TCP_Z_Height_Deviation.png"
plt.savefig(graph2, dpi=300)
plt.show()

print("\nFILES SAVED:")
print(detail_path)
print(summary_path)
print(graph1)
print(graph2)

print("\nSCRIPT 15 COMPLETED")
