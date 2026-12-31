# Automated Conveyor-Integrated Adhesive Dispensing for VDA 355 EV Battery Modules Using an ABB IRB 140 Robot with Optical Sensor Interlock and Safety Watchdog Control

**KKMM4833 Manufacturing Automation — Group 1 | Universiti Kebangsaan Malaysia (UKM)**

![CoppeliaSim EDU](https://img.shields.io/badge/CoppeliaSim-EDU-007ACC?style=flat-square)
![Lua](https://img.shields.io/badge/Lua-Control%20Script-2C2D72?style=flat-square&logo=lua&logoColor=white)
![MATLAB](https://img.shields.io/badge/MATLAB-Kinematics-0076A8?style=flat-square)
![Python](https://img.shields.io/badge/Python-Telemetry%20Analysis-3776AB?style=flat-square&logo=python&logoColor=white)
![ABB IRB 140](https://img.shields.io/badge/Robot-ABB%20IRB%20140-FF9E0F?style=flat-square)

---

## 1. Overview

This repository contains the CoppeliaSim EDU simulation scenes, closed-loop Lua robot controller, telemetry and console logs, and analytical MATLAB kinematic verification for an automated conveyor-integrated adhesive dispensing workcell. The cell uses a 6-DOF **ABB IRB 140** industrial manipulator to dispense a continuous `6.0 mm` adhesive bead around the `1,012.0 mm` top-flange perimeter of **VDA 355** EV battery modules, coordinated via an optical sensor interlock (`Station_Sensor`) and a spacing-based safety watchdog.

<p align="center">
  <img src="media/images/fig4_1_workcell_isometric.png" alt="Isometric view of the CoppeliaSim EDU VDA 355 adhesive dispensing cell" width="85%" />
  <br />
  <em>Figure 1: Isometric view of the CoppeliaSim EDU VDA 355 adhesive dispensing cell.</em>
</p>

> **Note:** Animated 2.0x simulation GIF demos for Scenarios 1–4 are embedded in [Section 4 (Animated Simulation Demos)](#animated-simulation-demos). Full 1.0x/2.0x MP4 walkthroughs are archived locally and on Google Drive.

---

## 2. Verified Performance & Kinematics Summary

| Metric / Parameter | Verified Value |
| :--- | :--- |
| **Target Workpiece** | VDA 355 EV battery module (`355.0 × 151.0 × 108.0 mm`; top flange `Z = 245.0 mm`; `1,012.0 mm` perimeter) |
| **Dispensing Parameters** | `6.0 mm` bead, `5.0 mm` standoff (`Z = 250.0 mm`), `100.0 mm/s` dispense speed, fixed `90°` perpendicular nozzle |
| **Standard 5-Module Batch (Scenario 1)** | Active batch time = `95.25 s` \| Avg line takt = `19.05 s/module` \| Throughput = `189.0 modules/hr` |
| **MATLAB Analytical FK Residual (`d6 = 215.0 mm`)** | `5.68e-14` to `1.42e-13 mm` (orientation error `≤ 2.29e-16`) |
| **CoppeliaSim FK Residual (Module 1 corners)** | `0.030` to `0.057 mm` (mean `0.043 mm`) |
| **MATLAB vs. CoppeliaSim V4 Joint-Angle Agreement** | Max difference = `0.010 deg` |

---

## 3. System Architecture & Closed-Loop Control

<p align="center">
  <img src="media/images/fig4_2_fsm_watchdog_architecture.png" alt="Closed-loop FSM and safety watchdog architecture" width="90%" />
  <br />
  <em>Figure 2: Closed-loop 6-state finite state machine (FSM) and safety watchdog control architecture.</em>
</p>

The closed-loop controller ([`simulation/scripts/CoppeliaSim_Overall_Lua_Script.lua`](simulation/scripts/CoppeliaSim_Overall_Lua_Script.lua)) orchestrates conveyor indexing, optical sensing, kinematic solving, and bead deposition through the following subsystems:

- **6-State Finite State Machine (FSM):** Manages cell sequencing across `STARTUP_CHECK` → `INFEED_START` → `SETTLE` (`0.25 s`) → `DISPENSE` (`8` segments) → `INDEX` → `STANDBY`.
- **Optical Sensor Interlock (`Station_Sensor`):** Detects module arrival and departure at the dispensing station to synchronize conveyor halting, centroid capture, and safe indexing.
- **Dynamic `(cx, cy)` Centroid Centering:** Dynamically centers the rectangular perimeter trajectory around each module's measured `(cx, cy)` position at the station prior to dispensing.
- **Custom 6-DOF Analytical Jacobian DLS IK:** Solves inverse kinematics online using Damped Least Squares (`λ = 0.03`, max `50 iter/step`) while maintaining the fixed `90°` perpendicular nozzle orientation at `Z = 250.0 mm`.
- **Module-Parented Sealant Bead Drawing:** Renders the `6.0 mm` adhesive bead directly parented to the active VDA 355 module so deposited beads travel downstream with the workpiece during indexing.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/figB_2a_dispensing_bead_closeup.png" alt="6.0 mm bead deposition at 5.0 mm standoff" width="100%" />
      <br />
      <em>(a) 6.0 mm bead deposition at 5.0 mm standoff.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/figB_2b_watchdog_jam_halt.png" alt="Scenario 3 JAM halt at 0.58 ud with safe Home lock" width="100%" />
      <br />
      <em>(b) Scenario 3 JAM halt at 0.58 ud with safe Home lock.</em>
    </td>
  </tr>
</table>

---

## 4. Multi-Scenario Safety Watchdog Validation

Module spacing is normalized in unit distance (`1.00 ud = 700.0 mm` nominal pitch) with a verified valid operating window of **`[0.70, 1.60] ud`**. Spacing outside this window triggers an immediate safety watchdog halt and locks the manipulator at its safe Home pose.

| Scenario | Profile | Module Pitch / Spacing | Outcome | Scene & Logs |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `Standard` | `1.00 ud` (`700.0 mm` nominal pitch) | **5/5 complete** | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Standard.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Standard.csv) · [Console](data/console_logs/Console_Log_Scenario1_Standard.txt) |
| **2** | `Irregular` | `0.80 / 1.40 / 0.75 / 1.20 ud` | **5/5 complete** | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Irregular.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Irregular.csv) · [Console](data/console_logs/Console_Log_Scenario2_Irregular.txt) |
| **3** | `Abnormal_Small` | M3 at `0.58 ud` (`50 mm` gap) | **`JAM` halt** (safe Home lock) | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Abnormal_Small.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Abnormal_Small.csv) · [Console](data/console_logs/Console_Log_Scenario3_Abnormal_Small.txt) |
| **4** | `Abnormal_Large` | M3 at `2.01 ud` (`1,050 mm` gap) | **`EMPTY` halt** (safe Home lock) | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Abnormal_Large.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Abnormal_Large.csv) · [Console](data/console_logs/Console_Log_Scenario4_Abnormal_Large.txt) |

### Animated Simulation Demos

#### Scenario 1 — Standard (`1.00 ud`, 5/5 complete)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario1_Standard_Iso_Full_2x.gif" alt="Scenario 1 Standard Isometric Full View (2.0x)" width="100%" />
      <br />
      <strong>Iso Full (2.0x)</strong>
    </td>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario1_Standard_Iso_CloseUp_2x.gif" alt="Scenario 1 Standard Isometric Close-Up (2.0x)" width="100%" />
      <br />
      <strong>Iso Close-Up (2.0x)</strong>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario1_Standard_Front_CloseUp_2x.gif" alt="Scenario 1 Standard Front Close-Up (2.0x)" width="100%" />
      <br />
      <strong>Front Close-Up (2.0x)</strong>
    </td>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario1_Standard_Top_CloseUp_2x.gif" alt="Scenario 1 Standard Top Close-Up (2.0x)" width="100%" />
      <br />
      <strong>Top Close-Up (2.0x)</strong>
    </td>
  </tr>
</table>

#### Scenario 2 — Irregular (`0.80 / 1.40 / 0.75 / 1.20 ud`, 5/5 complete)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario2_Irregular_Iso_CloseUp_2x.gif" alt="Scenario 2 Irregular Isometric Close-Up (2.0x)" width="100%" />
      <br />
      <strong>Iso Close-Up (2.0x)</strong>
    </td>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario2_Irregular_Front_CloseUp_2x.gif" alt="Scenario 2 Irregular Front Close-Up (2.0x)" width="100%" />
      <br />
      <strong>Front Close-Up (2.0x)</strong>
    </td>
  </tr>
</table>

#### Scenario 3 — Abnormal_Small (M3 at `0.58 ud` / `50 mm` gap → `JAM` halt)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario3_Abnormal_Small_Iso_CloseUp_2x.gif" alt="Scenario 3 Abnormal Small Isometric Close-Up JAM Halt (2.0x)" width="100%" />
      <br />
      <strong>Iso Close-Up — JAM Halt (2.0x)</strong>
    </td>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario3_Abnormal_Small_Front_CloseUp_2x.gif" alt="Scenario 3 Abnormal Small Front Close-Up JAM Halt (2.0x)" width="100%" />
      <br />
      <strong>Front Close-Up — JAM Halt (2.0x)</strong>
    </td>
  </tr>
</table>

#### Scenario 4 — Abnormal_Large (M3 at `2.01 ud` / `1,050 mm` gap → `EMPTY` halt)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario4_Abnormal_Large_Iso_CloseUp_2x.gif" alt="Scenario 4 Abnormal Large Isometric Close-Up EMPTY Halt (2.0x)" width="100%" />
      <br />
      <strong>Iso Close-Up — EMPTY Halt (2.0x)</strong>
    </td>
    <td align="center" width="50%">
      <img src="media/gifs/Scenario4_Abnormal_Large_Front_CloseUp_2x.gif" alt="Scenario 4 Abnormal Large Front Close-Up EMPTY Halt (2.0x)" width="100%" />
      <br />
      <strong>Front Close-Up — EMPTY Halt (2.0x)</strong>
    </td>
  </tr>
</table>

---

## 5. Verified Kinematics (Standard DH & CoppeliaSim V4 Reconciliation)

### Standard Denavit–Hartenberg (DH) Parameters

The analytical kinematic model of the ABB IRB 140 with the dispensing nozzle (`d6 = 215.0 mm`, comprising `65.0 mm` flange + `150.0 mm` nozzle) uses the following standard DH convention (`θ_2` offset = `-π/2`):

| Joint $i$ | $\theta_i$ (rad) | $d_i$ (mm) | $a_i$ (mm) | $\alpha_i$ (rad) |
| :---: | :---: | :---: | :---: | :---: |
| **1** | $q_1$ | `352.0` | `70.0` | $-\pi/2$ |
| **2** | $q_2 - \pi/2$ | `0.0` | `360.0` | $0$ |
| **3** | $q_3$ | `0.0` | `0.0` | $-\pi/2$ |
| **4** | $q_4$ | `380.0` | `0.0` | $+\pi/2$ |
| **5** | $q_5$ | `0.0` | `0.0` | $-\pi/2$ |
| **6** | $q_6$ | `215.0` *(65 mm flange + 150 mm nozzle)* | `0.0` | $0$ |

### CoppeliaSim V4 Frame & Sign Reconciliation

Cross-validation between MATLAB analytical IK/FK and the CoppeliaSim EDU V4 model confirms agreement within a maximum joint-angle difference of **`0.010 deg`** after accounting for the confirmed CoppeliaSim V4 scene conventions:

- **`/IRB140` Root Frame:** Positioned at `(0.0, 0.0, 0.0) mm`.
- **`J1` Axis Origin Offset:** Located at `(+69.0, 0.0, -77.1) mm` relative to `/IRB140`.
- **Joint Pitch Sign Convention:** Inverted positive rotation signs on **`J2`**, **`J3`**, and **`J5`** relative to the standard DH convention.

**Verification Scripts & Logs:**
- MATLAB analytical FK/IK verification script: [`kinematics_matlab/IRB140_FK_IK_Verification.m`](kinematics_matlab/IRB140_FK_IK_Verification.m)
- CoppeliaSim kinematic verification logs: [`kinematics_matlab/coppeliasim_logs/`](kinematics_matlab/coppeliasim_logs/) (`CoppeliaSim_DH_Output.txt`, `CoppeliaSim_FK_Output.txt`, `CoppeliaSim_IK_Output.txt`)
- CoppeliaSim Lua verification scripts: [`simulation/scripts/verification/run_FK_verification.lua`](simulation/scripts/verification/run_FK_verification.lua) and [`simulation/scripts/verification/run_IK_verification.lua`](simulation/scripts/verification/run_IK_verification.lua)

---

## 6. Repository Structure

```text
kkmm4833-group-1-abb-irb140-vda355-dispensing/
├── .gitignore
├── README.md
├── analysis_python/
│   └── .gitkeep
├── data/
│   ├── console_logs/
│   │   ├── Console_Log_Scenario1_Standard.txt
│   │   ├── Console_Log_Scenario2_Irregular.txt
│   │   ├── Console_Log_Scenario3_Abnormal_Small.txt
│   │   └── Console_Log_Scenario4_Abnormal_Large.txt
│   └── telemetry/
│       ├── VDA355_Conveyor_Log_Abnormal_Large.csv
│       ├── VDA355_Conveyor_Log_Abnormal_Small.csv
│       ├── VDA355_Conveyor_Log_Irregular.csv
│       └── VDA355_Conveyor_Log_Standard.csv
├── docs/
│   └── .gitkeep
├── kinematics_matlab/
│   ├── IRB140_FK_IK_Verification.m
│   └── coppeliasim_logs/
│       ├── CoppeliaSim_DH_Output.txt
│       ├── CoppeliaSim_FK_Output.txt
│       └── CoppeliaSim_IK_Output.txt
├── media/
│   ├── gifs/
│   │   ├── Scenario1_Standard_Front_CloseUp_2x.gif
│   │   ├── Scenario1_Standard_Iso_CloseUp_2x.gif
│   │   ├── Scenario1_Standard_Iso_Full_2x.gif
│   │   ├── Scenario1_Standard_Top_CloseUp_2x.gif
│   │   ├── Scenario2_Irregular_Front_CloseUp_2x.gif
│   │   ├── Scenario2_Irregular_Iso_CloseUp_2x.gif
│   │   ├── Scenario3_Abnormal_Small_Front_CloseUp_2x.gif
│   │   ├── Scenario3_Abnormal_Small_Iso_CloseUp_2x.gif
│   │   ├── Scenario4_Abnormal_Large_Front_CloseUp_2x.gif
│   │   └── Scenario4_Abnormal_Large_Iso_CloseUp_2x.gif
│   └── images/
│       ├── fig4_1_workcell_isometric.png
│       ├── fig4_2_fsm_watchdog_architecture.png
│       ├── figB_1a_scene_hierarchy_main.png
│       ├── figB_1b_scene_hierarchy_sensor.png
│       ├── figB_2a_dispensing_bead_closeup.png
│       └── figB_2b_watchdog_jam_halt.png
└── simulation/
    ├── scenes/
    │   ├── VDA355_Dispensing_IRB140_V4_Abnormal_Large.ttt
    │   ├── VDA355_Dispensing_IRB140_V4_Abnormal_Small.ttt
    │   ├── VDA355_Dispensing_IRB140_V4_Irregular.ttt
    │   └── VDA355_Dispensing_IRB140_V4_Standard.ttt
    └── scripts/
        ├── CoppeliaSim_Overall_Lua_Script.lua
        └── verification/
            ├── run_FK_verification.lua
            └── run_IK_verification.lua
```

---

## 7. How to Run & Reproduce

1. **CoppeliaSim EDU Simulation:**
   - Open any scenario scene file in [`simulation/scenes/`](simulation/scenes/) using **CoppeliaSim EDU** (e.g., `VDA355_Dispensing_IRB140_V4_Standard.ttt`).
   - Press **Play** to execute the closed-loop dispensing sequence, optical interlock, and safety watchdog controller.
   - Reference controller and kinematic verification scripts are stored in [`simulation/scripts/`](simulation/scripts/).

2. **MATLAB Analytical FK/IK Verification:**
   - Open MATLAB and run [`kinematics_matlab/IRB140_FK_IK_Verification.m`](kinematics_matlab/IRB140_FK_IK_Verification.m) to reproduce the Module 1 corner FK residuals (`5.68e-14` to `1.42e-13 mm`, orientation error `≤ 2.29e-16`) and the CoppeliaSim V4 joint-angle comparison (`max difference = 0.010 deg`).

3. **Python Telemetry Analysis:**
   - *Pending Member 3 integration in [`analysis_python/`](analysis_python/).*

---

## 8. Group 1 Roster & Contributions

| Name | Matric No. | Role & Contributions |
| :--- | :---: | :--- |
| **Ooi Jiazan** | `A200032` | **Group Leader** — CoppeliaSim 3D Workcell, Lua Closed-Loop Controller, DLS IK, Watchdog, Telemetry & Repo Integration |
| **Muhammad Qayyum Haikal Bin Hateem** | `A203074` | ABB IRB 140 Specs, Standard DH, Analytical FK/IK & MATLAB Verification |
| **Nur'Ain Jasmeen Binti Jamal** | `A202511` | Python Telemetry Post-Processing, Path/Velocity/Joint Plotting & Watchdog Analysis |
| **Nur Azreen Ayuni Binti Muhamad Faizul** | `A203798` | VDA 355 EV Battery Case Study, Robot Selection, Automation Evaluation & Master Slide Deck |
