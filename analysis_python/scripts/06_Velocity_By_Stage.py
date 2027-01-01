
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
OUTPUT_DIR = BASE_DIR / "Results_Tables"

OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(CSV_DIR / "Standard.csv")

stages = [
    "Stage3_Dispense1",
    "Stage3_Dispense2",
    "Stage3_Dispense3",
    "Stage3_Dispense4"
]

dispense = df[df["Stage"].isin(stages)].copy()

# Calculate velocity statistics for each stage
summary = dispense.groupby("Stage").agg(
    Records=("TCP_Speed_mm_s", "count"),
    Average_Speed=("TCP_Speed_mm_s", "mean"),
    Minimum_Speed=("TCP_Speed_mm_s", "min"),
    Maximum_Speed=("TCP_Speed_mm_s", "max"),
    Standard_Deviation=("TCP_Speed_mm_s", "std")
).reindex(stages)

# Count samples outside selected reference range
outside = dispense[
    (dispense["TCP_Speed_mm_s"] < 95) |
    (dispense["TCP_Speed_mm_s"] > 105)
].groupby("Stage").size()

summary["Samples_Outside_95_105"] = outside.reindex(
    stages, fill_value=0
)

print("\nVELOCITY ANALYSIS BY DISPENSING STAGE")
print("=" * 65)
print(summary.round(3).to_string())

# Save results
output_file = OUTPUT_DIR / "06_Velocity_By_Stage.csv"
summary.to_csv(output_file)

print("\nResults saved to:", output_file)
