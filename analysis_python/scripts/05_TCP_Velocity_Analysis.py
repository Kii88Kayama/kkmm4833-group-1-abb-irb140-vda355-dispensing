
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
GRAPH_DIR = BASE_DIR / "Graphs"
OUTPUT_DIR = BASE_DIR / "Results_Tables"

GRAPH_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(CSV_DIR / "Standard.csv")

# Select dispensing stages
stages = [
    "Stage3_Dispense1",
    "Stage3_Dispense2",
    "Stage3_Dispense3",
    "Stage3_Dispense4"
]

dispense = df[df["Stage"].isin(stages)].copy()

speed = dispense["TCP_Speed_mm_s"]

# Calculate velocity statistics
target_speed = 100.0
lower_limit = 95.0
upper_limit = 105.0

average_speed = speed.mean()
minimum_speed = speed.min()
maximum_speed = speed.max()
std_speed = speed.std()

within_limits = (
    (speed >= lower_limit) &
    (speed <= upper_limit)
)

percentage_within = within_limits.mean() * 100

print("TCP VELOCITY ANALYSIS - STANDARD SCENARIO")
print("=" * 50)
print(f"Target speed: {target_speed:.2f} mm/s")
print(f"Average speed: {average_speed:.3f} mm/s")
print(f"Minimum speed: {minimum_speed:.3f} mm/s")
print(f"Maximum speed: {maximum_speed:.3f} mm/s")
print(f"Standard deviation: {std_speed:.3f} mm/s")
print(f"Within 95-105 mm/s: {percentage_within:.2f}%")

# Plot velocity against simulation time
plt.figure(figsize=(12, 6))

plt.plot(
    dispense["Time_s"],
    speed,
    label="Actual TCP Speed"
)

plt.axhline(
    target_speed,
    linestyle="--",
    label="Target Speed (100 mm/s)"
)

plt.axhline(
    upper_limit,
    linestyle=":",
    label="Upper Reference (105 mm/s)"
)

plt.axhline(
    lower_limit,
    linestyle=":",
    label="Lower Reference (95 mm/s)"
)

plt.title("TCP Velocity Profile - Standard Scenario")
plt.xlabel("Simulation Time (s)")
plt.ylabel("TCP Speed (mm/s)")
plt.legend()
plt.grid(True)
plt.tight_layout()

output_path = GRAPH_DIR / "05_Standard_TCP_Velocity.png"
plt.savefig(output_path, dpi=300)
plt.show()

# Save numerical results
summary = pd.DataFrame([{
    "Target_Speed_mm_s": target_speed,
    "Average_Speed_mm_s": average_speed,
    "Minimum_Speed_mm_s": minimum_speed,
    "Maximum_Speed_mm_s": maximum_speed,
    "Standard_Deviation_mm_s": std_speed,
    "Within_95_105_Percent": percentage_within
}])

summary.to_csv(
    OUTPUT_DIR / "05_TCP_Velocity_Summary.csv",
    index=False
)

print("\nVelocity analysis completed.")
