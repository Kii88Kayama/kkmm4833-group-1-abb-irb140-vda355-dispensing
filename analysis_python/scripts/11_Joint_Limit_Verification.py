
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT FOLDER
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_DIR = BASE_DIR / "CSV_Data"
RESULT_DIR = BASE_DIR / "Results_Tables"

RESULT_DIR.mkdir(exist_ok=True)

# ==========================================
# 2. SCENARIO FILES
# ==========================================

files = {
    "Standard": "Standard.csv",
    "Irregular": "Irregular.csv",
    "Abnormal Small": "Abnormal_Small.csv",
    "Abnormal Large": "Abnormal_Large.csv"
}

# ABB IRB 140 joint limits (degrees)
joint_limits = {
    "Joint1_deg": (-180, 180),
    "Joint2_deg": (-90, 110),
    "Joint3_deg": (-230, 50),
    "Joint4_deg": (-200, 200),
    "Joint5_deg": (-115, 115),
    "Joint6_deg": (-400, 400)
}

results = []

# ==========================================
# 3. VERIFY JOINT LIMITS
# ==========================================

for scenario, filename in files.items():

    print("\n====================================")
    print("SCENARIO:", scenario)
    print("====================================")

    df = pd.read_csv(CSV_DIR / filename)

    dispensing = df[
        df["Stage"].astype(str).str.startswith(
            "Stage3_Dispense"
        )
    ].copy()

    for joint, limits in joint_limits.items():

        lower_limit, upper_limit = limits

        values = pd.to_numeric(
            dispensing[joint],
            errors="coerce"
        ).dropna()

        minimum = values.min()
        maximum = values.max()

        lower_clearance = minimum - lower_limit
        upper_clearance = upper_limit - maximum

        within_limits = (
            minimum >= lower_limit
            and maximum <= upper_limit
        )

        minimum_clearance = min(
            lower_clearance,
            upper_clearance
        )

        result = {
            "Scenario": scenario,
            "Joint": joint,
            "Minimum_Position_deg": minimum,
            "Maximum_Position_deg": maximum,
            "Lower_Limit_deg": lower_limit,
            "Upper_Limit_deg": upper_limit,
            "Lower_Clearance_deg": lower_clearance,
            "Upper_Clearance_deg": upper_clearance,
            "Minimum_Clearance_deg": minimum_clearance,
            "Within_Limits": within_limits
        }

        results.append(result)

        status = "PASS" if within_limits else "FAIL"

        print(
            f"{joint}: {status} | "
            f"Position: {minimum:.3f}° to "
            f"{maximum:.3f}° | "
            f"Minimum clearance: "
            f"{minimum_clearance:.3f}°"
        )

# ==========================================
# 4. SAVE RESULTS
# ==========================================

summary = pd.DataFrame(results)

output_file = (
    RESULT_DIR /
    "11_Joint_Limit_Verification.csv"
)

summary.to_csv(output_file, index=False)

print("\n====================================")
print("JOINT LIMIT VERIFICATION COMPLETED")
print("====================================")

print("Total joint checks:", len(summary))
print("Passed checks:", summary["Within_Limits"].sum())
print("Failed checks:", (~summary["Within_Limits"]).sum())

print("\nResults saved to:")
print(output_file)
