
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
GRAPH_DIR = BASE_DIR / "Graphs"

GRAPH_DIR.mkdir(exist_ok=True)

# Read Standard scenario data
df = pd.read_csv(CSV_DIR / "Standard.csv")

# Create TCP position graph
plt.figure(figsize=(12, 6))

plt.plot(df["Time_s"], df["TCP_X_mm"],
         label="TCP X Position")

plt.plot(df["Time_s"], df["TCP_Y_mm"],
         label="TCP Y Position")

plt.plot(df["Time_s"], df["TCP_Z_mm"],
         label="TCP Z Position")

plt.title("TCP Position vs Simulation Time - Standard Scenario")
plt.xlabel("Simulation Time (s)")
plt.ylabel("TCP Position (mm)")

plt.legend()
plt.grid(True)
plt.tight_layout()

# Save graph
output_path = GRAPH_DIR / "02_Standard_TCP_Position.png"
plt.savefig(output_path, dpi=300)

plt.show()

print("Graph successfully generated!")
print(f"Saved at: {output_path}")
