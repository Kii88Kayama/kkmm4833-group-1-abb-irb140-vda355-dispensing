
import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
OUTPUT_DIR = BASE_DIR / "Results_Tables"

OUTPUT_DIR.mkdir(exist_ok=True)

# CSV files to inspect
scenarios = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

report = []

for scenario, filename in scenarios.items():

    file_path = CSV_DIR / filename

    print("\n" + "=" * 65)
    print(f"SCENARIO: {scenario}")
    print("=" * 65)

    # Read CSV
    df = pd.read_csv(file_path)

    # Basic information
    print(f"\nNumber of rows: {len(df)}")
    print(f"Number of columns: {len(df.columns)}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes.to_string())

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))

    print("\nStatistical summary:")
    print(df.describe().to_string())

    # Identify possible time column
    time_columns = [
        col for col in df.columns
        if any(word in col.lower()
               for word in ["time", "timestamp", "sim_time"])
    ]

    if time_columns:
        for col in time_columns:
            print(f"\nTime column: {col}")
            print(f"Minimum: {df[col].min()}")
            print(f"Maximum: {df[col].max()}")

    # Save scenario summary
    report.append({
        "Scenario": scenario,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing Values": int(df.isnull().sum().sum()),
        "Time Columns": ", ".join(time_columns)
    })

# Save combined inspection summary
summary = pd.DataFrame(report)

summary_path = OUTPUT_DIR / "01_Data_Inspection_Summary.csv"
summary.to_csv(summary_path, index=False)

print("\n" + "=" * 65)
print("INSPECTION COMPLETED")
print("=" * 65)
print(summary.to_string(index=False))
print(f"\nSummary saved to: {summary_path}")
