
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# 1. FOLDER SETTINGS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "CSV_Data"
RESULT_DIR = BASE_DIR / "Results_Tables"

RESULT_DIR.mkdir(exist_ok=True)

files = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

# Project target values
TARGET_X_WIDTH = 151.0
TARGET_Y_LENGTH = 355.0
TARGET_Z = 250.0
TARGET_TCP_SPEED = 100.0

# Joint limits used in the previous analysis
joint_limits = {
    "Joint1_deg": (-180, 180),
    "Joint2_deg": (-90, 110),
    "Joint3_deg": (-230, 50),
    "Joint4_deg": (-200, 200),
    "Joint5_deg": (-115, 115),
    "Joint6_deg": (-400, 400)
}

# Production results obtained from Script 13
production_data = {
    "Standard": {
        "Modules": 5,
        "Batch_Time_s": 95.25,
        "Takt_Time_s": 19.05,
        "Throughput_per_hr": 188.98
    },
    "Irregular": {
        "Modules": 5,
        "Batch_Time_s": 96.00,
        "Takt_Time_s": 19.20,
        "Throughput_per_hr": 187.50
    },
    "Abnormal Small": {
        "Modules": 2,
        "Batch_Time_s": 36.60,
        "Takt_Time_s": 18.30,
        "Throughput_per_hr": 196.72
    },
    "Abnormal Large": {
        "Modules": 2,
        "Batch_Time_s": 41.10,
        "Takt_Time_s": 20.55,
        "Throughput_per_hr": 175.18
    }
}

# Watchdog results obtained from console logs
watchdog_data = {
    "Standard": {
        "Watchdog": "EMPTY",
        "Distance_unit_pitch": 1.61,
        "Classification": "Normal batch completion"
    },
    "Irregular": {
        "Watchdog": "EMPTY",
        "Distance_unit_pitch": 1.63,
        "Classification": "Normal batch completion"
    },
    "Abnormal Small": {
        "Watchdog": "JAM",
        "Distance_unit_pitch": 0.56,
        "Classification": "Abnormal jam detected"
    },
    "Abnormal Large": {
        "Watchdog": "EMPTY",
        "Distance_unit_pitch": 1.63,
        "Classification": "Abnormal empty-belt condition"
    }
}

# ==========================================
# 2. ANALYSIS
# ==========================================

master_results = []
joint_results = []

for scenario, filename in files.items():

    print("\n========================================")
    print("ANALYSING:", scenario)
    print("========================================")

    df = pd.read_csv(CSV_DIR / filename)

    # Select dispensing records only
    dispensing = df[
        df["Stage"].astype(str).str.startswith("Stage3_Dispense")
    ].copy()

    # --------------------------------------
    # A. TCP PATH GEOMETRY
    # --------------------------------------

    module_dimensions = []

    for module_id, group in dispensing.groupby("Module_ID"):

        x_width = group["TCP_X_mm"].max() - group["TCP_X_mm"].min()
        y_length = group["TCP_Y_mm"].max() - group["TCP_Y_mm"].min()

        z_deviation = (
            group["TCP_Z_mm"] - TARGET_Z
        ).abs().max()

        module_dimensions.append({
            "Module_ID": module_id,
            "X_Width_mm": x_width,
            "Y_Length_mm": y_length,
            "Z_Max_Deviation_mm": z_deviation
        })

    dimension_df = pd.DataFrame(module_dimensions)

    mean_x_width = dimension_df["X_Width_mm"].mean()
    mean_y_length = dimension_df["Y_Length_mm"].mean()
    max_z_deviation = dimension_df["Z_Max_Deviation_mm"].max()

    # --------------------------------------
    # B. TCP VELOCITY
    # --------------------------------------

    velocity = dispensing["TCP_Speed_mm_s"].dropna()

    mean_velocity = velocity.mean()
    velocity_std = velocity.std()

    within_band = (
        (velocity >= 95) & (velocity <= 105)
    ).sum()

    velocity_percentage = (
        within_band / len(velocity) * 100
        if len(velocity) > 0 else 0
    )

    # --------------------------------------
    # C. JOINT MOVEMENT AND LIMITS
    # --------------------------------------

    maximum_joint_range = 0
    all_joint_limits_pass = True

    for joint, (lower_limit, upper_limit) in joint_limits.items():

        minimum = dispensing[joint].min()
        maximum = dispensing[joint].max()
        joint_range = maximum - minimum

        passed = (
            minimum >= lower_limit and
            maximum <= upper_limit
        )

        if not passed:
            all_joint_limits_pass = False

        maximum_joint_range = max(
            maximum_joint_range, joint_range
        )

        joint_results.append({
            "Scenario": scenario,
            "Joint": joint,
            "Minimum_deg": minimum,
            "Maximum_deg": maximum,
            "Range_deg": joint_range,
            "Lower_Limit_deg": lower_limit,
            "Upper_Limit_deg": upper_limit,
            "Result": "PASS" if passed else "FAIL"
        })

    # --------------------------------------
    # D. DISPENSING DURATION
    # --------------------------------------

    module_durations = []

    for module_id, group in dispensing.groupby("Module_ID"):

        duration = (
            group["Time_s"].max() -
            group["Time_s"].min()
        )

        module_durations.append(duration)

    mean_dispensing_duration = np.mean(module_durations)

    # --------------------------------------
    # E. PRODUCTION PERFORMANCE
    # --------------------------------------

    production = production_data[scenario]

    # --------------------------------------
    # F. WATCHDOG
    # --------------------------------------

    watchdog = watchdog_data[scenario]

    # --------------------------------------
    # G. MASTER RESULTS
    # --------------------------------------

    master_results.append({
        "Scenario": scenario,
        "Modules_Processed": production["Modules"],
        "Batch_Time_s": production["Batch_Time_s"],
        "Takt_Time_s": production["Takt_Time_s"],
        "Throughput_modules_hr": production["Throughput_per_hr"],
        "Mean_Dispensing_Duration_s": mean_dispensing_duration,
        "Mean_TCP_Speed_mm_s": mean_velocity,
        "TCP_Speed_SD_mm_s": velocity_std,
        "Velocity_Within_95_105_percent": velocity_percentage,
        "Mean_X_Width_mm": mean_x_width,
        "Mean_Y_Length_mm": mean_y_length,
        "Maximum_Z_Deviation_mm": max_z_deviation,
        "Maximum_Joint_Range_deg": maximum_joint_range,
        "Joint_Limit_Check": (
            "PASS" if all_joint_limits_pass else "FAIL"
        ),
        "Watchdog_Status": watchdog["Watchdog"],
        "Watchdog_Distance_unit_pitch": watchdog["Distance_unit_pitch"],
        "Watchdog_Classification": watchdog["Classification"]
    })

    print("Modules processed:", production["Modules"])
    print(f"Mean TCP speed: {mean_velocity:.3f} mm/s")
    print(f"Velocity within 95-105 mm/s: {velocity_percentage:.2f}%")
    print(f"Mean X width: {mean_x_width:.4f} mm")
    print(f"Mean Y length: {mean_y_length:.4f} mm")
    print(f"Maximum Z deviation: {max_z_deviation:.6f} mm")
    print("Joint limit verification:",
          "PASS" if all_joint_limits_pass else "FAIL")
    print("Watchdog:", watchdog["Watchdog"])

# ==========================================
# 3. SAVE MASTER SUMMARY
# ==========================================

master_df = pd.DataFrame(master_results)

master_path = (
    RESULT_DIR / "16_Overall_Performance_Summary.csv"
)

master_df.to_csv(master_path, index=False)

# ==========================================
# 4. SAVE JOINT VERIFICATION DETAILS
# ==========================================

joint_df = pd.DataFrame(joint_results)

joint_path = (
    RESULT_DIR / "16_Overall_Joint_Verification.csv"
)

joint_df.to_csv(joint_path, index=False)

# ==========================================
# 5. DISPLAY RESULTS
# ==========================================

print("\n========================================")
print("OVERALL PERFORMANCE SUMMARY")
print("========================================")

print(master_df.round(4).to_string(index=False))

print("\n========================================")
print("JOINT LIMIT VERIFICATION")
print("========================================")

print(joint_df.round(4).to_string(index=False))

print("\n========================================")
print("FILES SAVED")
print("========================================")

print(master_path)
print(joint_path)

print("\nSCRIPT 16 COMPLETED SUCCESSFULLY")
