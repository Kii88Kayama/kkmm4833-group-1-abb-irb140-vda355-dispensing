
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

# Find low-speed dispensing records
mask = (
    df["Stage"].isin(stages) &
    (df["TCP_Speed_mm_s"] < 95)
)

low_indices = df.index[mask]

columns = [
    "Time_s",
    "Module_ID",
    "Line_State",
    "Stage",
    "TCP_X_mm",
    "TCP_Y_mm",
    "TCP_Z_mm",
    "TCP_Speed_mm_s"
]

records = []

# Extract two records before and after each low-speed sample
for idx in low_indices:

    start = max(0, idx - 2)
    end = min(len(df), idx + 3)

    section = df.iloc[start:end].copy()

    section["Low_Speed_Event"] = (
        section.index == idx
    )

    records.append(section)

result = pd.concat(records)

print("\nVELOCITY TRANSITION INVESTIGATION")
print("=" * 90)

for idx in low_indices:

    event = df.loc[idx]

    print(
        f"\nModule {event['Module_ID']} | "
        f"{event['Stage']} | "
        f"Time: {event['Time_s']} s"
    )

    start = max(0, idx - 2)
    end = min(len(df), idx + 3)

    section = result[
        (result.index >= start) &
        (result.index < end)
    ]

    print(
        section[columns + ["Low_Speed_Event"]]
        .to_string(index=False)
    )

# Export results
output_file = OUTPUT_DIR / "08_Velocity_Transition_Records.csv"

result[columns + ["Low_Speed_Event"]].to_csv(
    output_file,
    index=False
)

print("\nResults saved to:", output_file)
