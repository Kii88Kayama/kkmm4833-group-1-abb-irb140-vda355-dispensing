
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
RESULT_DIR = BASE_DIR / "Results_Tables"
GRAPH_DIR = BASE_DIR / "Graphs"

RESULT_DIR.mkdir(exist_ok=True)
GRAPH_DIR.mkdir(exist_ok=True)

files = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

# Watchdog information verified from CoppeliaSim console logs
watchdog_info = {
    "Standard": {
        "Event": "EMPTY after final module",
        "Details": "1.61 unit pitches (1130 mm)",
        "Response": "Conveyor stopped; robot held at Home",
        "Classification": "Normal batch completion"
    },
    "Irregular": {
        "Event": "EMPTY after final module",
        "Details": "1.63 unit pitches (1140 mm)",
        "Response": "Conveyor stopped; robot held at Home",
        "Classification": "Batch completion"
    },
    "Abnormal Small": {
        "Event": "JAM",
        "Details": "0.56 unit pitch; 40 mm gap",
        "Response": "Conveyor and robot halted",
        "Classification": "Abnormal condition detected"
    },
    "Abnormal Large": {
        "Event": "EMPTY",
        "Details": "1.63 unit pitches (1140 mm)",
        "Response": "Conveyor stopped; robot held at Home",
        "Classification": "Abnormal empty-belt condition"
    }
}

state_results = []
transition_results = []
watchdog_results = []

for scenario, filename in files.items():

    print("\n==========================================")
    print("SCENARIO:", scenario)
    print("==========================================")

    df = pd.read_csv(CSV_DIR / filename)

    # Count each line state
    state_counts = df["Line_State"].value_counts()

    print("\nLINE STATE COUNTS:")
    print(state_counts.to_string())

    for state, count in state_counts.items():
        state_results.append({
            "Scenario": scenario,
            "Line_State": state,
            "Sample_Count": count
        })

    # Identify changes in line state
    df["Previous_State"] = df["Line_State"].shift(1)

    changes = df[
        df["Line_State"] != df["Previous_State"]
    ].copy()

    print("\nLINE STATE TRANSITIONS:")

    for _, row in changes.iterrows():
        previous = row["Previous_State"]
        current = row["Line_State"]
        time = row["Time_s"]

        if pd.notna(previous):
            print(
                f"{time:.2f} s: "
                f"{previous} -> {current}"
            )

            transition_results.append({
                "Scenario": scenario,
                "Time_s": time,
                "Previous_State": previous,
                "Current_State": current
            })

    # Conveyor and sensor indicators
    stopped_samples = (df["Conveyor_Vel_mm_s"] == 0).sum()
    sensor_zero_samples = (df["Part_Sensor"] == 0).sum()

    info = watchdog_info[scenario]

    watchdog_results.append({
        "Scenario": scenario,
        "Watchdog_Event": info["Event"],
        "Details": info["Details"],
        "System_Response": info["Response"],
        "Classification": info["Classification"],
        "Zero_Conveyor_Speed_Samples": stopped_samples,
        "Sensor_Zero_Samples": sensor_zero_samples,
        "Final_Line_State": df["Line_State"].iloc[-1],
        "Final_Conveyor_Speed_mm_s": df["Conveyor_Vel_mm_s"].iloc[-1]
    })

    print("\nWATCHDOG INFORMATION:")
    print("Event:", info["Event"])
    print("Details:", info["Details"])
    print("Response:", info["Response"])
    print("Classification:", info["Classification"])

    print("\nFINAL TELEMETRY:")
    print("Final line state:", df["Line_State"].iloc[-1])
    print("Final conveyor speed:",
          df["Conveyor_Vel_mm_s"].iloc[-1], "mm/s")

# Convert results into tables
state_df = pd.DataFrame(state_results)
transition_df = pd.DataFrame(transition_results)
watchdog_df = pd.DataFrame(watchdog_results)

# Save tables
state_path = RESULT_DIR / "14_Line_State_Counts.csv"
transition_path = RESULT_DIR / "14_Line_State_Transitions.csv"
watchdog_path = RESULT_DIR / "14_Watchdog_Comparison.csv"

state_df.to_csv(state_path, index=False)
transition_df.to_csv(transition_path, index=False)
watchdog_df.to_csv(watchdog_path, index=False)

# Plot watchdog comparison
plt.figure(figsize=(10, 5))

labels = watchdog_df["Scenario"]
values = watchdog_df["Zero_Conveyor_Speed_Samples"]

plt.bar(labels, values)
plt.title("Zero Conveyor Speed Samples Across Scenarios")
plt.xlabel("Simulation Scenario")
plt.ylabel("Number of Samples")
plt.xticks(rotation=15)
plt.tight_layout()

graph_path = GRAPH_DIR / "14_Zero_Conveyor_Speed_Comparison.png"
plt.savefig(graph_path, dpi=300)
plt.show()

print("\n==========================================")
print("WATCHDOG COMPARISON SUMMARY")
print("==========================================")

print(watchdog_df.to_string(index=False))

print("\nFILES SAVED:")
print(state_path)
print(transition_path)
print(watchdog_path)
print(graph_path)

print("\nSCRIPT 14 COMPLETED")
