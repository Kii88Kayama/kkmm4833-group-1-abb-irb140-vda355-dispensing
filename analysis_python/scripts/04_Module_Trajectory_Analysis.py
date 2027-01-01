
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
OUTPUT_DIR = BASE_DIR / "Results_Tables"

OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(CSV_DIR / "Standard.csv")

# Select dispensing records only
stages = [
    "Stage3_Dispense1",
    "Stage3_Dispense2",
    "Stage3_Dispense3",
    "Stage3_Dispense4"
]

dispense = df[df["Stage"].isin(stages)].copy()

# Analyse each module separately
results = []

for module_id, group in dispense.groupby("Module_ID"):

    print("\n" + "=" * 55)
    print(f"MODULE {module_id}")
    print("=" * 55)

    print("Total dispensing records:", len(group))

    print("\nStage record counts:")
    print(group["Stage"].value_counts().reindex(stages, fill_value=0))

    print("\nTCP position ranges:")

    for axis in ["TCP_X_mm", "TCP_Y_mm", "TCP_Z_mm"]:
        minimum = group[axis].min()
        maximum = group[axis].max()

        print(f"{axis}: {minimum:.3f} to {maximum:.3f} mm")

    # Save results
    results.append({
        "Module_ID": module_id,
        "Records": len(group),
        "X_Min_mm": group["TCP_X_mm"].min(),
        "X_Max_mm": group["TCP_X_mm"].max(),
        "Y_Min_mm": group["TCP_Y_mm"].min(),
        "Y_Max_mm": group["TCP_Y_mm"].max(),
        "Z_Min_mm": group["TCP_Z_mm"].min(),
        "Z_Max_mm": group["TCP_Z_mm"].max()
    })

# Export results
summary = pd.DataFrame(results)

output_file = OUTPUT_DIR / "04_Module_Trajectory_Summary.csv"
summary.to_csv(output_file, index=False)

print("\n" + "=" * 55)
print("MODULE TRAJECTORY SUMMARY")
print("=" * 55)
print(summary.round(3).to_string(index=False))

print("\nResults saved to:", output_file)
