
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RESULT_DIR = BASE_DIR / "Results_Tables"
GRAPH_DIR = BASE_DIR / "Graphs"

RESULT_DIR.mkdir(exist_ok=True)
GRAPH_DIR.mkdir(exist_ok=True)

# Data obtained from CoppeliaSim console logs
data = {
    "Scenario": [
        "Standard",
        "Irregular",
        "Abnormal Small",
        "Abnormal Large"
    ],
    "Modules_Processed": [5, 5, 2, 2],
    "Batch_Time_s": [95.25, 96.00, 36.60, 41.10]
}

df = pd.DataFrame(data)

# Calculate production performance
df["Average_Takt_Time_s"] = (
    df["Batch_Time_s"] / df["Modules_Processed"]
)

df["Throughput_modules_hr"] = (
    df["Modules_Processed"] / df["Batch_Time_s"] * 3600
)

# Display results
print("\n==============================================")
print("PRODUCTION PERFORMANCE ANALYSIS")
print("==============================================")

print(df.round(2).to_string(index=False))

# Save results
output_path = RESULT_DIR / "13_Production_Performance_Summary.csv"
df.to_csv(output_path, index=False)

# Plot batch processing time
plt.figure(figsize=(9, 5))
plt.bar(df["Scenario"], df["Batch_Time_s"])
plt.title("Batch Processing Time Comparison")
plt.xlabel("Simulation Scenario")
plt.ylabel("Batch Processing Time (seconds)")
plt.xticks(rotation=15)
plt.tight_layout()

graph1 = GRAPH_DIR / "13_Batch_Processing_Time.png"
plt.savefig(graph1, dpi=300)
plt.show()

# Plot throughput
plt.figure(figsize=(9, 5))
plt.bar(df["Scenario"], df["Throughput_modules_hr"])
plt.title("Production Throughput Comparison")
plt.xlabel("Simulation Scenario")
plt.ylabel("Throughput (modules/hour)")
plt.xticks(rotation=15)
plt.tight_layout()

graph2 = GRAPH_DIR / "13_Production_Throughput.png"
plt.savefig(graph2, dpi=300)
plt.show()

print("\nFiles saved:")
print(output_path)
print(graph1)
print(graph2)

print("\nPRODUCTION PERFORMANCE ANALYSIS COMPLETED")
