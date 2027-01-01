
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

# Select dispensing records
dispense = df[df["Stage"].isin(stages)].copy()

# Extract samples below 95 mm/s
low_speed = dispense[
    dispense["TCP_Speed_mm_s"] < 95
].copy()

# Select useful columns
columns = [
    "Time_s",
    "Module_ID",
    "Stage",
    "TCP_X_mm",
    "TCP_Y_mm",
    "TCP_Z_mm",
    "TCP_Speed_mm_s"
]

result = low_speed[columns].sort_values("Time_s")

print("\nLOW VELOCITY SAMPLE INVESTIGATION")
print("=" * 75)
print("Total low-speed samples:", len(result))
print("\nDetailed records:")
print(result.to_string(index=False))

# Save detailed records
output_file = OUTPUT_DIR / "07_Low_Velocity_Records.csv"
result.to_csv(output_file, index=False)

print("\nRecords saved to:", output_file)
