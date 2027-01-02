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

> **Note:** Animated 2.0x simulation GIF demos for Scenarios 1–4 are embedded in [Section 6 (Multi-Scenario Safety Watchdog Validation)](#6-multi-scenario-safety-watchdog-validation). Full 1.0x/2.0x MP4 walkthroughs are archived locally and on Google Drive.

### Declaration of AI Assistance

> Gemini and Google Antigravity were used as engineering support tools during this project for Lua/MATLAB/Markdown documentation structuring, simulation debugging assistance, and repository organization. All kinematic derivations, CoppeliaSim scene parameters, control logic, and verification outputs were independently checked and validated by Group 1.

---

## 2. ABB IRB 140 Manipulator Specifications & Model

The **ABB IRB 140** is a compact 6-DOF articulated industrial robot equipped with a 3-axis spherical wrist (`6 kg` payload, `810 mm` reach to Axis 5, `±0.03 mm` ISO 9283 position repeatability, and `IP67` protection rating). Its high rigidity, fast wrist reorientation, and compact pedestal footprint make it well suited for continuous-path precision adhesive dispensing, and it is natively supported in CoppeliaSim EDU.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/fig_robot_iso_closeup.png" alt="Isometric view of ABB IRB 140 with 150.0 mm dispensing nozzle in CoppeliaSim EDU" width="100%" />
      <br />
      <em>(a) Isometric view: CoppeliaSim EDU 3D model of the ABB IRB 140 fitted with the 150.0 mm dispensing nozzle.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/fig_robot_annotated.png" alt="Annotated left-side profile of ABB IRB 140 showing Joints 1-6, links, wrist flange, and dispensing nozzle" width="100%" />
      <br />
      <em>(b) Annotated left-side profile: Joints 1–6, link lengths, 65.0 mm wrist flange, and 150.0 mm dispensing nozzle (d6 = 215.0 mm).</em>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/fig_robot_front_profile.png" alt="Front profile of ABB IRB 140 pedestal base, wrist flange, and vertical dispensing nozzle" width="100%" />
      <br />
      <em>(c) Front profile: pedestal base, wrist flange alignment, and vertical dispensing nozzle.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/fig_robot_side_profile_right.png" alt="Right-side profile of ABB IRB 140 showing drive housings, forearm geometry, and end-effector mount" width="100%" />
      <br />
      <em>(d) Right-side profile: opposing view of J2/J3 drive housings, forearm geometry, and end-effector mount.</em>
    </td>
  </tr>
</table>

<p align="center">
  <em>Figure 2: Multi-view ABB IRB 140 manipulator showcase and annotated kinematic component breakdown (d6 = 215.0 mm).</em>
</p>

### 2.1 Technical Specifications

*Verified against the ABB IRB 140 datasheet and Product Specification (`3HAC041346-001`):*

| Specification | Value |
| :--- | :--- |
| **Configuration** | 6-DOF articulated arm with 3-axis spherical wrist |
| **Payload** | `6 kg` |
| **Reach (to Axis 5)** | `810 mm` |
| **Position Repeatability** | `±0.03 mm` (ISO 9283 test average) |
| **Maximum TCP Velocity / Acceleration** | `2.5 m/s` / `20 m/s²` |
| **Manipulator Mass** | `98 kg` |
| **Protection Rating** | `IP67` (standard) |
| **Verified Kinematic Link Dimensions** | `d1 = 352 mm`, `a1 = 70 mm`, `a2 = 360 mm`, `d4 = 380 mm`, Wrist Flange = `65 mm`, Dispensing Nozzle = `150 mm` → `d6 = 215 mm` |

### 2.2 6-DOF Joint Architecture, Working Ranges & Maximum Speeds

| Joint | Type | Kinematic Function | Working Range | Max Speed |
| :---: | :---: | :--- | :---: | :---: |
| **`J1`** | Revolute | Base yaw rotation around vertical pedestal | `+180° to −180°` | `200°/s` |
| **`J2`** | Revolute | Shoulder pitch (positions upper arm `a2 = 360 mm`) | `+110° to −90°` | `200°/s` |
| **`J3`** | Revolute | Elbow pitch (positions forearm `d4 = 380 mm`) | `+50° to −230°` | `260°/s` |
| **`J4`** | Revolute | Forearm roll around link axis | `+200° to −200°` | `360°/s` |
| **`J5`** | Revolute | Spherical wrist pitch (maintains 90° vertical nozzle) | `+115° to −115°` | `360°/s` |
| **`J6`** | Revolute | Wrist / tool flange roll | `+400° to −400°` | `450°/s` |

### 2.3 Manipulator Configuration Comparison & Selection Justification

| Criteria | Cartesian | SCARA | Delta | Articulated (Selected) |
| :--- | :--- | :--- | :--- | :--- |
| **Typical DOF** | 3 | 4 | 3–4 | 6 |
| **Movement** | Linear | Mainly planar | Parallel | Flexible 3D |
| **Orientation Flexibility** | Low | Moderate | Limited | High |
| **Operating Speed** | High | High | Very high | High |
| **Programming Complexity** | Low | Moderate | Moderate | High |
| **Workspace** | Rectangular | Cylindrical | Dome-shaped | Complex 3D |
| **Dispensing Suitability** | Suitable | Suitable | Application dependent | **Highly suitable** |

The **ABB IRB 140** articulated manipulator is selected because it combines 6-DOF spatial motion, `810 mm` reach, `6 kg` payload capacity, and `±0.03 mm` ISO 9283 position repeatability (ABB Robotics 2019). Its 3-axis spherical wrist enables decoupled analytical inverse kinematics for strict `90°` vertical nozzle orientation along the VDA 355 perimeter while preserving full 3D orientation flexibility for more complex future EV battery enclosures. In addition, native model support in CoppeliaSim EDU (Rohmer et al. 2013) enables complete virtual commissioning and kinematic verification.

---

## 3. Industrial Case Study, Manufacturing Process & Assembly Type

In electric vehicle (EV) battery pack manufacturing, standardized **VDA 355** aluminum module enclosures (`355.0 × 151.0 × 108.0 mm`; top flange at `Z = 245.0 mm`) must receive a continuous, void-free `6.0 mm` waterproof sealant / structural adhesive bead around the entire `1,012.0 mm` perimeter flange prior to top-lid placement. Consistent bead geometry and standoff control are critical to achieving **IP67/IP68** environmental ingress protection against dust and moisture.

- **Manufacturing Process — Discrete Manufacturing:** Individual standardized VDA 355 EV battery modules are fabricated, sealed as distinct units, and subsequently assembled into full traction battery packs in high-volume production.
- **Automation Type — Programmable Automation:** The 6-DOF ABB IRB 140 executes software-defined continuous-path dispensing trajectories and configurable spacing watchdog tolerances, allowing rapid reprogramming for alternative battery module sizes or adhesive bead profiles without mechanical re-tooling.

```text
Module Housing Preparation & Surface Cleaning
                     ↓
Automated Perimeter Adhesive Dispensing (ABB IRB 140 — This Workcell)
                     ↓
Top-Lid Placement & Compression Sealing
                     ↓
Adhesive Curing & IP67/IP68 Leak Inspection
```

*See [Section 2.3 (Manipulator Configuration Comparison & Selection Justification)](#23-manipulator-configuration-comparison--selection-justification) and [Section 9 (Automation Evaluation, Implementation Challenges & Industry 4.0 Roadmap)](#9-automation-evaluation-implementation-challenges--industry-40-roadmap) for the full configuration trade-off, qualitative engineering assessment, and Industry 4.0 upgrade roadmap.*

---

## 4. Verified Performance & Kinematics Summary

| Metric / Parameter | Verified Value |
| :--- | :--- |
| **Target Workpiece** | VDA 355 EV battery module (`355.0 × 151.0 × 108.0 mm`; top flange `Z = 245.0 mm`; `1,012.0 mm` perimeter) |
| **Dispensing Parameters** | `6.0 mm` bead, `5.0 mm` standoff (`Z = 250.0 mm`), `100.0 mm/s` dispense speed, fixed `90°` perpendicular nozzle |
| **Standard 5-Module Batch (Scenario 1)** | Active batch time = `95.25 s` \| Avg line takt = `19.05 s/module` \| Throughput = `189.0 modules/hr` |
| **MATLAB Analytical FK Residual (`d6 = 215.0 mm`)** | `5.68e-14` to `1.42e-13 mm` (orientation error `≤ 2.29e-16`) |
| **CoppeliaSim FK Residual (Module 1 corners)** | `0.030` to `0.057 mm` (mean `0.043 mm`) |
| **MATLAB vs. CoppeliaSim V4 Joint-Angle Agreement** | Max difference = `0.010 deg` |

---

## 5. System Architecture & Closed-Loop Control

<p align="center">
  <img src="media/images/fig4_2_fsm_watchdog_architecture.png" alt="Closed-loop FSM and safety watchdog architecture" width="90%" />
  <br />
  <em>Figure 3: Closed-loop 6-state finite state machine (FSM) and safety watchdog control architecture.</em>
</p>

The closed-loop controller ([`simulation/scripts/CoppeliaSim_Overall_Lua_Script.lua`](simulation/scripts/CoppeliaSim_Overall_Lua_Script.lua)) orchestrates conveyor indexing, optical sensing, kinematic solving, and bead deposition through the following subsystems:

- **6-State Finite State Machine (FSM):** Manages cell sequencing across `STARTUP_CHECK` → `INFEED_START` → `SETTLE` (`0.25 s`) → `DISPENSE` (`8` segments) → `INDEX` → `STANDBY`.
- **Optical Sensor Interlock (`Station_Sensor`):** Detects module arrival and departure at the dispensing station to synchronize conveyor halting, centroid capture, and safe indexing.
- **Dynamic `(cx, cy)` Centroid Centering:** Dynamically centers the rectangular perimeter trajectory around each module's measured `(cx, cy)` position at the station prior to dispensing.
- **Custom 6-DOF Analytical Jacobian DLS IK:** Solves inverse kinematics online using Damped Least Squares (`λ = 0.03`, max `50 iter/step`) while maintaining the fixed `90°` perpendicular nozzle orientation at `Z = 250.0 mm`.
- **Module-Parented Sealant Bead Drawing:** Renders the `6.0 mm` adhesive bead directly parented to the active VDA 355 module so deposited beads travel downstream with the workpiece during indexing.

### Multi-View Workcell & Dispensing Inspection (Scenario 1 Standard)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/fig_view_iso_standoff.png" alt="Isometric view of ABB IRB 140 over VDA 355 module at station centerline" width="100%" />
      <br />
      <em>(a) Isometric view: ABB IRB 140 positioned over VDA 355 module at station centerline.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/fig_view_front_standoff.png" alt="Front view showing 150.0 mm nozzle maintaining 90 degree vertical orientation and 5.0 mm standoff" width="100%" />
      <br />
      <em>(b) Front view: 150.0 mm nozzle maintaining 90° vertical orientation and 5.0 mm standoff (Z = 250.0 mm).</em>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/fig_view_side_standoff.png" alt="Side view showing Station_Sensor aligned with module centroid across efficientConveyor" width="100%" />
      <br />
      <em>(c) Side view: Station_Sensor (-X beam) aligned with module centroid across efficientConveyor.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/fig_view_top_dispense.png" alt="Top-down view of closed 355.0 x 151.0 mm dispensing path alignment" width="100%" />
      <br />
      <em>(d) Top-down view: closed 355.0 × 151.0 mm (1,012.0 mm perimeter) dispensing path alignment.</em>
    </td>
  </tr>
</table>

<p align="center">
  <img src="media/images/figB_2a_dispensing_bead_closeup.png" alt="6.0 mm blue sealant bead deposition at 5.0 mm standoff" width="65%" />
  <br />
  <em>Close-up: 6.0 mm blue sealant bead deposition at 5.0 mm standoff (Z = 250.0 mm).</em>
</p>

<details>
<summary><strong>Expand CoppeliaSim Scene Hierarchy Tree</strong></summary>

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/figB_1a_scene_hierarchy_main.png" alt="CoppeliaSim main scene hierarchy tree" width="100%" />
      <br />
      <em>(a) Main workcell hierarchy (/IRB140, conveyor, and VDA 355 modules).</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/figB_1b_scene_hierarchy_sensor.png" alt="CoppeliaSim optical sensor hierarchy" width="100%" />
      <br />
      <em>(b) Station_Sensor optical interlock hierarchy.</em>
    </td>
  </tr>
</table>

</details>

---

## 6. Multi-Scenario Safety Watchdog Validation

Module spacing is normalized in unit distance (`1.00 ud = 700.0 mm` nominal pitch) with a verified valid operating window of **`[0.70, 1.60] ud`**. Spacing outside this window triggers an immediate safety watchdog halt and locks the manipulator at its safe Home pose.

| Scenario | Profile | Module Pitch / Spacing | Outcome | Scene & Logs |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `Standard` | `1.00 ud` (`700.0 mm` nominal pitch) | **5/5 complete** | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Standard.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Standard.csv) · [Console](data/console_logs/Console_Log_Scenario1_Standard.txt) |
| **2** | `Irregular` | `0.80 / 1.40 / 0.75 / 1.20 ud` | **5/5 complete** | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Irregular.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Irregular.csv) · [Console](data/console_logs/Console_Log_Scenario2_Irregular.txt) |
| **3** | `Abnormal_Small` | M3 at `0.58 ud` (`50 mm` gap) | **`JAM` halt** (safe Home lock) | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Abnormal_Small.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Abnormal_Small.csv) · [Console](data/console_logs/Console_Log_Scenario3_Abnormal_Small.txt) |
| **4** | `Abnormal_Large` | M3 at `2.01 ud` (`1,050 mm` gap) | **`EMPTY` halt** (safe Home lock) | [Scene](simulation/scenes/VDA355_Dispensing_IRB140_V4_Abnormal_Large.ttt) · [Telemetry](data/telemetry/VDA355_Conveyor_Log_Abnormal_Large.csv) · [Console](data/console_logs/Console_Log_Scenario4_Abnormal_Large.txt) |

### Watchdog Fault-State Snapshots

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/figB_2b_watchdog_jam_halt.png" alt="Scenario 3 JAM halt at 0.58 ud with /IRB140 locked at Home" width="100%" />
      <br />
      <em>(a) Scenario 3 JAM halt (0.58 ud / 50 mm gap): conveyor stopped and /IRB140 locked at Home.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/fig_watchdog_empty_halt.png" alt="Scenario 4 EMPTY halt at 2.01 ud in STANDBY" width="100%" />
      <br />
      <em>(b) Scenario 4 EMPTY halt (2.01 ud / 1,050 mm gap): belt stopped automatically in STANDBY.</em>
    </td>
  </tr>
</table>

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

## 7. Verified Kinematics: DH Parameters, Forward/Inverse Kinematics & MATLAB Validation

### 7.1 Denavit–Hartenberg (DH) Parameters & Coordinate Frames

The 6-DOF ABB IRB 140 kinematic chain is formulated using the **Standard Denavit–Hartenberg (DH)** convention, where each link frame $\{i\}$ is related to $\{i-1\}$ by four geometric parameters:

- **$\theta_i$ (Joint angle):** Rotation about the $z_{i-1}$ axis from $x_{i-1}$ to $x_i$ (revolute joint variable).
- **$d_i$ (Link offset):** Translation along the $z_{i-1}$ axis from the origin of $\{i-1\}$ to the intersection of $z_{i-1}$ with $x_i$.
- **$a_i$ (Link length):** Distance along the $x_i$ axis from $z_{i-1}$ to $z_i$.
- **$\alpha_i$ (Link twist):** Rotation about the $x_i$ axis from $z_{i-1}$ to $z_i$.

<p align="center">
  <img src="media/images/fig3_1_irb140_dh_frames.png" alt="Standard DH coordinate frame assignment for the ABB IRB 140 at zero calibration position" width="700" />
  <br />
  <em>Figure 4: Standard DH coordinate frame assignment for the ABB IRB 140 at zero calibration position (d6 = 215 mm; TCP at (665, 0, 712) mm). Crossed circles denote +Y joint axes directed into the XZ plane.</em>
</p>

#### Zero-Pose Coordinate Frame Origins

| Coordinate Frame | Origin $(X, Y, Z)$ (mm) | Physical Location |
| :--- | :---: | :--- |
| **World `{W}` / Base `{0}`** | `(0, 0, 0)` | Robot base mounting plane |
| **Frame `{1}`** | `(70, 0, 352)` | Shoulder pivot ($a_1 = 70$, $d_1 = 352$) |
| **Frames `{2}` / `{3}`** | `(70, 0, 712)` | Elbow pivot ($z = d_1 + a_2 = 712$) |
| **Frames `{4}` / `{5}`** | `(450, 0, 712)` | Spherical wrist center ($x = a_1 + d_4 = 450$) |
| **Flange** | `(515, 0, 712)` | Tool mounting flange ($+65\text{ mm}$) |
| **Frame `{6}` (TCP)** | `(665, 0, 712)` | Dispensing nozzle tip ($+150\text{ mm}$ nozzle; $d_6 = 215\text{ mm}$) |

#### Standard DH Parameter Table

| Joint $i$ | $\theta_i^{\mathrm{DH}}$ (rad) | $d_i$ (mm) | $a_i$ (mm) | $\alpha_i$ (rad) |
| :---: | :---: | :---: | :---: | :---: |
| **1** | $\theta_1$ | `352` | `70` | $-\pi/2$ |
| **2** | $\theta_2 - \pi/2$ | `0` | `360` | $0$ |
| **3** | $\theta_3$ | `0` | `0` | $-\pi/2$ |
| **4** | $\theta_4$ | `380` | `0` | $+\pi/2$ |
| **5** | $\theta_5$ | `0` | `0` | $-\pi/2$ |
| **6** | $\theta_6$ | `215` *(65 mm flange + 150 mm nozzle)* | `0` | $0$ |

Each homogeneous link transformation $A_i$ and the full base-to-TCP kinematic chain $T_0^6$ follow:

```math
A_i = \begin{bmatrix}
\cos\theta_i^{\mathrm{DH}} & -\sin\theta_i^{\mathrm{DH}}\cos\alpha_i & \sin\theta_i^{\mathrm{DH}}\sin\alpha_i & a_i\cos\theta_i^{\mathrm{DH}} \\
\sin\theta_i^{\mathrm{DH}} & \cos\theta_i^{\mathrm{DH}}\cos\alpha_i & -\cos\theta_i^{\mathrm{DH}}\sin\alpha_i & a_i\sin\theta_i^{\mathrm{DH}} \\
0 & \sin\alpha_i & \cos\alpha_i & d_i \\
0 & 0 & 0 & 1
\end{bmatrix}
```

```math
T_0^6 = A_1 A_2 A_3 A_4 A_5 A_6 = \begin{bmatrix}
R_0^6 & P_0^6 \\
0 & 1
\end{bmatrix}
```

> One consistent Standard DH frame convention is maintained across the analytical equations below, the MATLAB verification script, and the CoppeliaSim V4 reconciliation mapping.

---

### 7.2 Forward Kinematics ($T_0^6$) & Worked Calculation

Forward Kinematics (FK) evaluates the end-effector pose $(R_0^6, P_0^6)$ directly from the six joint angles $(\theta_1, \dots, \theta_6)$ by multiplying the positioning arm chain $T_0^3 = A_1 A_2 A_3$ and spherical wrist rotation $R_3^6 = R_3^4 R_4^5 R_5^6$.

Using shorthand $c_i = \cos\theta_i$, $s_i = \sin\theta_i$, $c_{23} = \cos(\theta_2 + \theta_3)$, and $s_{23} = \sin(\theta_2 + \theta_3)$:

```math
T_0^3 = A_1 A_2 A_3 = \begin{bmatrix}
c_1 s_{23} & s_1 & c_1 c_{23} & c_1(70 + 360 s_2) \\
s_1 s_{23} & -c_1 & s_1 c_{23} & s_1(70 + 360 s_2) \\
c_{23} & 0 & -s_{23} & 352 + 360 c_2 \\
0 & 0 & 0 & 1
\end{bmatrix}
```

```math
R_3^6 = \begin{bmatrix}
c_4 c_5 c_6 - s_4 s_6 & -c_4 c_5 s_6 - s_4 c_6 & -c_4 s_5 \\
s_4 c_5 c_6 + c_4 s_6 & -s_4 c_5 s_6 + c_4 c_6 & -s_4 s_5 \\
s_5 c_6 & -s_5 s_6 & c_5
\end{bmatrix}
```

Extending $d_4 = 380\text{ mm}$ along $z_3$ yields the spherical wrist center $P_w$, and extending $d_6 = 215\text{ mm}$ along the tool axis $z_6$ yields the nozzle TCP position $P_0^6$:

```math
P_w = \begin{bmatrix}
c_1(70 + 360 s_2 + 380 c_{23}) \\
s_1(70 + 360 s_2 + 380 c_{23}) \\
352 + 360 c_2 - 380 s_{23}
\end{bmatrix},
\qquad
P_0^6 = P_w + 215\, R_0^6 \begin{bmatrix}
0 \\
0 \\
1
\end{bmatrix}
```

<details>
<summary><strong>Expand Individual Link Transformation Matrices (A₁–A₆)</strong></summary>

```math
A_1 = \begin{bmatrix}
c_1 & 0 & -s_1 & 70 c_1 \\
s_1 & 0 & c_1 & 70 s_1 \\
0 & -1 & 0 & 352 \\
0 & 0 & 0 & 1
\end{bmatrix},
\qquad
A_2 = \begin{bmatrix}
s_2 & c_2 & 0 & 360 s_2 \\
-c_2 & s_2 & 0 & -360 c_2 \\
0 & 0 & 1 & 0 \\
0 & 0 & 0 & 1
\end{bmatrix}
```

```math
A_3 = \begin{bmatrix}
c_3 & 0 & -s_3 & 0 \\
s_3 & 0 & c_3 & 0 \\
0 & -1 & 0 & 0 \\
0 & 0 & 0 & 1
\end{bmatrix},
\qquad
A_4 = \begin{bmatrix}
c_4 & 0 & s_4 & 0 \\
s_4 & 0 & -c_4 & 0 \\
0 & 1 & 0 & 380 \\
0 & 0 & 0 & 1
\end{bmatrix}
```

```math
A_5 = \begin{bmatrix}
c_5 & 0 & -s_5 & 0 \\
s_5 & 0 & c_5 & 0 \\
0 & -1 & 0 & 0 \\
0 & 0 & 0 & 1
\end{bmatrix},
\qquad
A_6 = \begin{bmatrix}
c_6 & -s_6 & 0 & 0 \\
s_6 & c_6 & 0 & 0 \\
0 & 0 & 1 & 215 \\
0 & 0 & 0 & 1
\end{bmatrix}
```

</details>

#### Worked FK Example (Module 1, Corner 1)

| $\theta_1$ | $\theta_2$ | $\theta_3$ | $\theta_4$ | $\theta_5$ | $\theta_6$ | Sum Check |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `-23.366°` | `15.057°` | `23.075°` | `0.000°` | `51.868°` | `-23.366°` | $\theta_2 + \theta_3 = 38.132^\circ$, $\theta_2 + \theta_3 + \theta_5 = 90.000^\circ$ |

Because $\theta_4 = 0^\circ$ and $\theta_2 + \theta_3 + \theta_5 = 90^\circ$, the nozzle points strictly vertically downward with tool approach vector $R_0^6[0, 0, 1]^T = [0, 0, -1]^T$. Substituting into $P_w$ and $P_0^6$:

1. **Radial wrist reach:** $70 + 360\sin(15.057^\circ) + 380\cos(38.132^\circ) = 70 + 93.52 + 298.90 = 462.42\text{ mm}$
2. **Wrist center $(P_{wx}, P_{wy})$:** $P_{wx} = 462.42\cos(-23.366^\circ) = 424.50\text{ mm}$, $P_{wy} = 462.42\sin(-23.366^\circ) = -183.40\text{ mm}$
3. **Wrist elevation $P_{wz}$:** $P_{wz} = 352 + 360\cos(15.057^\circ) - 380\sin(38.132^\circ) = 352 + 347.64 - 234.64 = 465.00\text{ mm}$
4. **Nozzle TCP position ($215\text{ mm}$ downward tool offset):**

```math
P_0^6 = (424.50,\; -183.40,\; 465.00 - 215.00) = (424.5,\; -183.4,\; 250.0)\ \mathrm{mm}
```

This reproduces target Corner 1 to double-precision floating-point accuracy (`8.04e-14 mm` residual in MATLAB).

---

### 7.3 Decoupled Inverse Kinematics & Worked Calculation

Because the last three joint axes ($z_3, z_4, z_5$) intersect at the spherical wrist center $P_w$, Inverse Kinematics (IK) decouples analytically into a **3-DOF position sub-problem** (Joints 1–3) and a **3-DOF orientation sub-problem** (Joints 4–6) for the fixed downward nozzle orientation:

```math
R_0^6 = \begin{bmatrix}
1 & 0 & 0 \\
0 & -1 & 0 \\
0 & 0 & -1
\end{bmatrix}
```

**Position Sub-Problem (Joints 1–3):**

```math
P_w = P_0^6 - 215 \begin{bmatrix}
0 \\
0 \\
-1
\end{bmatrix},
\qquad
\theta_1 = \mathrm{atan2}(P_{wy}, P_{wx})
```

```math
r = \sqrt{P_{wx}^2 + P_{wy}^2} - 70, \qquad s = P_{wz} - 352
```

```math
\cos\beta = \frac{r^2 + s^2 - 360^2 - 380^2}{2(360)(380)}, \qquad \theta_3 = \beta - 90^\circ
```

```math
\theta_2 = \mathrm{atan2}(r, s) - \mathrm{atan2}(380\sin\beta,\ 360 + 380\cos\beta)
```

**Orientation Sub-Problem (Joints 4–6):**

```math
M = R_3^6 = (R_0^3)^T R_0^6
```

For the strictly vertical downward dispensing orientation $R_0^6 = \mathrm{diag}(1, -1, -1)$, the spherical wrist solution simplifies directly to:

```math
\theta_4 = 0^\circ, \qquad \theta_5 = 90^\circ - \theta_2 - \theta_3, \qquad \theta_6 = \theta_1
```

#### Worked IK Example (Module 1, Corner 1 Target `(424.5, -183.4, 250.0) mm`)

| Step | Result |
| :--- | :--- |
| Wrist center $P_w = P_0^6 - 215[0, 0, -1]^T$ | `(424.5, -183.4, 465.0) mm` |
| Base yaw $\theta_1 = \mathrm{atan2}(-183.4, 424.5)$ | `-23.366°` |
| Planar reach $r$ and elevation $s$ | `r = 392.42 mm`, `s = 113.00 mm` |
| Elbow angle $\cos\beta = -0.3919$ (positive elbow-up root) | `β = 113.075°`, `θ3 = 23.075°` |
| Shoulder pitch $\theta_2 = 73.936^\circ - 58.879^\circ$ | `15.057°` |
| Spherical wrist ($\theta_4, \theta_5, \theta_6$) | `θ4 = 0.000°`, `θ5 = 51.868°`, `θ6 = -23.366°` |

Selecting the positive elbow-up root of $\beta$ keeps all four VDA 355 perimeter corners comfortably inside the ABB IRB 140 joint limits and well clear of the $\theta_5 = 0^\circ$ wrist singularity.

---

### 7.4 MATLAB Verification & CoppeliaSim V4 Reconciliation

#### Analytical IK Results (Base at World Origin, `d6 = 215.0 mm`)

| Waypoint | Target $(X, Y, Z)$ (mm) | $\theta_1$ (°) | $\theta_2$ (°) | $\theta_3$ (°) | $\theta_4$ (°) | $\theta_5$ (°) | $\theta_6$ (°) | FK Position Residual |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Corner 1** | `(424.5, -183.4, 250.0)` | `-23.37` | `15.06` | `23.08` | `0.00` | `51.87` | `-23.37` | `8.04e-14 mm` |
| **Corner 2** | `(575.5, -183.4, 250.0)` | `-17.68` | `34.14` | `-5.02` | `0.00` | `60.88` | `-17.68` | `1.42e-13 mm` |
| **Corner 3** | `(575.5, +171.6, 250.0)` | `+16.60` | `33.66` | `-4.24` | `0.00` | `60.58` | `+16.60` | `8.04e-14 mm` |
| **Corner 4** | `(424.5, +171.6, 250.0)` | `+22.01` | `14.44` | `23.89` | `0.00` | `51.68` | `+22.01` | `5.68e-14 mm` |

#### CoppeliaSim V4 Frame & Sign Reconciliation

Cross-validation between MATLAB analytical IK/FK and the CoppeliaSim EDU V4 model confirms agreement within **`0.010°`** across all 24 joint values (4 corners × 6 joints) after applying the confirmed CoppeliaSim V4 scene conventions:

- **`/IRB140` Root Frame:** Positioned at `(0.0, 0.0, 0.0) mm`.
- **`J1` Axis Origin Offset:** Located at `(+69.0, 0.0, -77.1) mm` relative to `/IRB140`.
- **Joint Pitch Sign Convention:** Inverted positive rotation signs on **`J2`**, **`J3`**, and **`J5`** relative to the Standard DH convention.

| Waypoint | MATLAB (Scene Convention) `[J1..J6]` (°) | CoppeliaSim V4 Log `[J1..J6]` (°) | Max $\lvert\Delta q\rvert$ |
| :--- | :--- | :--- | :---: |
| **Corner 1** | `[-27.289, +1.576, -28.128, 0.000, -63.448, -27.289]` | `[-27.29, +1.57, -28.13, 0.00, -63.44, -27.29]` | `0.008°` |
| **Corner 2** | `[-19.905, -19.367, -3.822, 0.000, -66.811, -19.905]` | `[-19.91, -19.37, -3.82, 0.00, -66.81, -19.91]` | `0.005°` |
| **Corner 3** | `[+18.716, -18.795, -4.587, 0.000, -66.618, +18.716]` | `[+18.71, -18.80, -4.58, 0.00, -66.62, +18.71]` | `0.007°` |
| **Corner 4** | `[+25.767, +2.430, -28.951, 0.000, -63.480, +25.767]` | `[+25.76, +2.42, -28.95, 0.00, -63.48, +25.76]` | `0.010°` |

<p align="center">
  <img src="media/images/fig3_2_matlab_fk_ik_verification.png" alt="MATLAB Command Window output for analytical FK residuals and CoppeliaSim V4 joint-angle comparison" width="85%" />
  <br />
  <em>Figure 5: MATLAB Command Window output confirming 10⁻¹⁴–10⁻¹³ mm analytical FK residuals and 0.010° agreement with CoppeliaSim V4.</em>
</p>

**Verification Scripts & Logs:**
- MATLAB analytical FK/IK verification script: [`kinematics_matlab/IRB140_FK_IK_Verification.m`](kinematics_matlab/IRB140_FK_IK_Verification.m)
- CoppeliaSim kinematic verification logs: [`kinematics_matlab/coppeliasim_logs/`](kinematics_matlab/coppeliasim_logs/) (`CoppeliaSim_DH_Output.txt`, `CoppeliaSim_FK_Output.txt`, `CoppeliaSim_IK_Output.txt`)
- CoppeliaSim Lua verification scripts: [`simulation/scripts/verification/run_FK_verification.lua`](simulation/scripts/verification/run_FK_verification.lua) and [`simulation/scripts/verification/run_IK_verification.lua`](simulation/scripts/verification/run_IK_verification.lua)

---

## 8. Quantitative Telemetry Analysis (Python)

Post-processing of the four CoppeliaSim telemetry logs (`data/telemetry/`) was performed across 16 Python scripts ([`analysis_python/scripts/`](analysis_python/scripts/)), producing 19 structured CSV summary tables ([`analysis_python/results_tables/`](analysis_python/results_tables/)) and 10 diagnostic plots ([`media/images/python_plots/`](media/images/python_plots/)).

### 8.1 Production Performance, Cycle Consistency & Watchdog Summary

| Scenario | Modules Processed | Active Batch Time (s) | Mean Dispense Duration (s) | Avg Takt Time (s/module) | Throughput (modules/hr) | Watchdog Event & Distance |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Standard** | `5` | `95.25` | `10.15` | `19.05` | `188.98` | `EMPTY` at `1.61 ud` (`1,130 mm`) — normal completion |
| **Irregular** | `5` | `96.00` | `10.15` | `19.20` | `187.50` | `EMPTY` at `1.63 ud` (`1,140 mm`) — normal completion |
| **Abnormal Small** | `2` | `36.60` | `10.15` | `18.30`* | `196.72`* | `JAM` at `0.56 ud` (`40 mm` gap) — safe halt |
| **Abnormal Large** | `2` | `41.10` | `10.15` | `20.55`* | `175.18`* | `EMPTY` at `1.63 ud` (`1,140 mm`) — safe halt |

*\*Short-batch caveat: `Abnormal Small` and `Abnormal Large` terminate after only 2 modules when the spacing watchdog triggers; their average takt time and extrapolated hourly throughput reflect truncated 2-module runs rather than steady-state 5-module production.*

### 8.2 TCP Path Geometry, Standoff Accuracy & Speed Stability

| Scenario | Modules Analysed | Mean X Width (mm) | Mean Y Length (mm) | Mean Z Height (mm) | Max $\lvert\Delta Z\rvert$ (mm) | Mean TCP Speed (mm/s) | Within `95–105%` of `100 mm/s` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Standard** | `5` | `151.0010` | `355.0002` | `249.9999` | `0.001` | `98.97` | `98.53%` |
| **Irregular** | `5` | `151.0008` | `355.0000` | `249.9999` | `0.001` | `98.97` | `98.53%` |
| **Abnormal Small** | `2` | `151.0005` | `355.0000` | `249.9999` | `0.001` | `98.97` | `98.53%` |
| **Abnormal Large** | `2` | `151.0005` | `355.0000` | `249.9999` | `0.001` | `98.97` | `98.53%` |

- Nominal VDA 355 flange path (`151.0 × 355.0 mm` at `Z = 250.0 mm`) is held within `≤ 0.0010 mm` in X, `≤ 0.0002 mm` in Y, and `Max |ΔZ| = 0.001 mm` across every dispensed module.

### 8.3 Joint Limit & Wrist-Singularity Verification (All 4 Scenarios)

| Joint | Standard Min / Max (°) | Standard Range (°) | All-Scenario Envelope (°) | ABB IRB 140 Limits (°) | Status |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`J1`** | `-27.55` / `+26.51` | `54.06` | `-27.69` to `+26.51` | `-180` to `+180` | **PASS** |
| **`J2`** | `-19.48` / `+9.03` | `28.51` | `-19.53` to `+9.03` | `-90` to `+110` | **PASS** |
| **`J3`** | `-34.86` / `-3.68` | `31.18` | `-34.86` to `-3.61` | `-230` to `+50` | **PASS** |
| **`J4`** | `0.00` / `0.00` | `0.00` | `0.00` to `0.00` | `-200` to `+200` | **PASS** |
| **`J5`** | `-66.85` / `-63.42` | `3.42` | `-66.86` to `-63.42` | `-115` to `+115` | **PASS** |
| **`J6`** | `-27.55` / `+26.51` | `54.06` | `-27.69` to `+26.51` | `-400` to `+400` | **PASS** |

- Across all four scenarios, **`J4 = 0.00°`** identically, **`J6 = J1`** identically (confirming yaw cancellation for the fixed vertical nozzle), and **`J5`** remains within `[-66.86°, -63.42°]`, preserving a **`≥ 63.42°` margin** away from the `J5 = 0°` spherical wrist singularity.

### 8.4 Selected Telemetry Diagnostic Plots

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/python_plots/02_Standard_TCP_Position.png" alt="Standard scenario TCP X, Y, Z position over time" width="100%" />
      <br />
      <em>(a) Standard TCP position vs. time: repeatable 5-module X/Y cycles and constant Z = 250.0 mm standoff during dispensing.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/python_plots/03_Standard_Dispensing_Trajectory.png" alt="Standard scenario X-Y dispensing trajectory across 5 modules" width="100%" />
      <br />
      <em>(b) Standard X–Y dispensing trajectory: slight top/bottom spread reflects dynamic (cx, cy) centering across 5 modules.</em>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/python_plots/05_Standard_TCP_Velocity.png" alt="Standard scenario TCP dispensing velocity over time" width="100%" />
      <br />
      <em>(c) Standard TCP velocity: steady 100.0 mm/s plateaus; diagonal drops bridge inter-module indexing gaps and 20 mm/s spikes are 50 ms end-of-edge remainders on the 151 mm sides.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/python_plots/09_Standard_Joint_Movement.png" alt="Standard scenario J1 to J6 joint angle trajectories over time" width="100%" />
      <br />
      <em>(d) Standard J1–J6 joint trajectories: smooth cyclic motion with J4 = 0° and J6 = J1 throughout all 5 modules.</em>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="media/images/python_plots/10_Joint_Range_Comparison.png" alt="Joint range comparison across all four scenarios" width="100%" />
      <br />
      <em>(e) Joint range comparison across all four scenarios: consistent angular envelopes well inside ABB IRB 140 limits.</em>
    </td>
    <td align="center" width="50%">
      <img src="media/images/python_plots/13_Batch_Processing_Time.png" alt="Batch processing time comparison across all four scenarios" width="100%" />
      <br />
      <em>(f) Active batch processing time across scenarios: 95.25 s (Standard) and 96.00 s (Irregular) vs. early watchdog halts at 36.60 s and 41.10 s.</em>
    </td>
  </tr>
</table>

<p align="center">
  <em>Figure 6: Selected Python telemetry diagnostic plots (four additional plots are archived in <a href="media/images/python_plots/"><code>media/images/python_plots/</code></a>).</em>
</p>

---

## 9. Automation Evaluation, Implementation Challenges & Industry 4.0 Roadmap

### 9.1 Advantages, Limitations & Throughput Sensitivity

| Aspect | Advantages | Limitations |
| :--- | :--- | :--- |
| **Productivity** | Automated, repeatable production cycles (`188.98 modules/hr` Standard; `187.50 modules/hr` Irregular) | Production halts during upstream spacing or system faults |
| **Precision** | Controlled TCP path (`≤ 0.0010 mm` X, `≤ 0.0002 mm` Y, Max \|ΔZ\| = `0.001 mm`) and fixed 90° nozzle | Requires periodic TCP and optical sensor calibration |
| **Safety** | Automated detection of abnormal module spacing (`[0.70, 1.60] ud` JAM/EMPTY watchdog) | Requires certified industrial guarding and safety controllers physically |
| **Product Quality** | Consistent `100.0 mm/s` dispensing (`98.53%` within `95–105 mm/s`) for uniform bead geometry | Graphical bead only; actual adhesive rheology and curing not simulated |
| **Labour** | Reduces repetitive manual dispensing and chemical exposure | Requires skilled automation and maintenance personnel |
| **Cost** | Potential long-term operational savings via consistent takt and reduced scrap | High upfront capital investment and ongoing maintenance cost |
| **Flexibility** | Reprogrammable for alternative module footprints or trajectories | Product geometry changes require path reprogramming and validation |

- **Throughput Sensitivity:** Irregular valid spacing (`0.75–1.40 ud`) produces only a **0.78%** throughput reduction relative to uniform spacing (`(188.98 − 187.50) / 188.98 × 100 = 0.78%`), confirming robust tolerance to upstream feed variations.

### 9.2 Industrial Implementation Challenges & Simulation Boundaries

| Challenge | Proposed Engineering Mitigation |
| :--- | :--- |
| **Robot & Sensor Calibration** | Scheduled TCP tool-frame and optical beam alignment checks |
| **High Initial Investment** | Structured cost-benefit and return on investment (ROI) evaluation |
| **Equipment Breakdown** | Preventive and data-driven predictive maintenance scheduling |
| **Industrial Safety Requirements** | Certified safety fencing, E-stops, light curtains, and safety PLCs |

CoppeliaSim bead deposition is kinematic and graphical only—physical trials are required to validate adhesive viscosity, dispensing flow rate, curing behavior, and IP67/IP68 bond strength. Similarly, the Lua spacing watchdog operates as a software process-fault monitor and does not replace certified industrial safety hardware on the factory floor.

### 9.3 Industry 4.0 Upgrades & Future Trends

| Technology | Proposed Cell Integration | Expected Manufacturing Benefit |
| :--- | :--- | :--- |
| **Industrial IoT (IIoT)** | Real-time telemetry streaming of robot, conveyor, and sensor states | Continuous production monitoring and OEE tracking |
| **Machine Vision** | Inline 2D/3D inspection of bead width, continuity, and flange alignment | Automated zero-defect quality control |
| **Artificial Intelligence** | Historical telemetry analytics for fault prediction (Bousdekis et al. 2021) | Reduced unplanned downtime via predictive maintenance |
| **Digital Twin** | Live synchronization between physical cell and virtual model (Huang et al. 2021) | Real-time process optimization and virtual commissioning |
| **Advanced Sensors** | Inline nozzle standoff, dispensing pressure, and adhesive flow monitoring | Closed-loop bead consistency across viscosity drift |
| **PLC & SCADA** | Factory-floor supervisory control and batch logging integration | Standardized line coordination and unit-level traceability |

---

## 10. Repository Structure

```text
kkmm4833-group-1-abb-irb140-vda355-dispensing/
├── .gitignore
├── README.md
├── analysis_python/
│   ├── results_tables/                # 19 summary & detail CSV tables (01–16)
│   └── scripts/                       # 16 Python telemetry analysis scripts (01–16)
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
│       ├── python_plots/              # 10 diagnostic PNG plots (02, 03, 05, 09, 10, 13–15)
│       ├── fig3_1_irb140_dh_frames.png
│       ├── fig3_2_matlab_fk_ik_verification.png
│       ├── fig4_1_workcell_isometric.png
│       ├── fig4_2_fsm_watchdog_architecture.png
│       ├── figB_1a_scene_hierarchy_main.png
│       ├── figB_1b_scene_hierarchy_sensor.png
│       ├── figB_2a_dispensing_bead_closeup.png
│       ├── figB_2b_watchdog_jam_halt.png
│       ├── fig_robot_annotated.png
│       ├── fig_robot_front_profile.png
│       ├── fig_robot_iso_closeup.png
│       ├── fig_robot_side_profile_right.png
│       ├── fig_view_front_standoff.png
│       ├── fig_view_iso_standoff.png
│       ├── fig_view_side_standoff.png
│       ├── fig_view_top_dispense.png
│       └── fig_watchdog_empty_halt.png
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

## 11. How to Run & Reproduce

1. **CoppeliaSim EDU Simulation:**
   - Open any scenario scene file in [`simulation/scenes/`](simulation/scenes/) using **CoppeliaSim EDU** (e.g., `VDA355_Dispensing_IRB140_V4_Standard.ttt`).
   - Press **Play** to execute the closed-loop dispensing sequence, optical interlock, and safety watchdog controller.
   - Reference controller and kinematic verification scripts are stored in [`simulation/scripts/`](simulation/scripts/).

2. **MATLAB Analytical FK/IK Verification:**
   - Open MATLAB and run [`kinematics_matlab/IRB140_FK_IK_Verification.m`](kinematics_matlab/IRB140_FK_IK_Verification.m) to reproduce the Module 1 corner FK residuals (`5.68e-14` to `1.42e-13 mm`, orientation error `≤ 2.29e-16`) and the CoppeliaSim V4 joint-angle comparison (`max difference = 0.010 deg`).

3. **Python Telemetry Analysis:**
   - Pre-generated CSV summary tables and diagnostic plots are available directly in [`analysis_python/results_tables/`](analysis_python/results_tables/) and [`media/images/python_plots/`](media/images/python_plots/).
   - To re-run the 16 original scripts in [`analysis_python/scripts/`](analysis_python/scripts/) (requires `pandas` and `matplotlib`), copy the four telemetry CSVs from `data/telemetry/VDA355_Conveyor_Log_*.csv` into `analysis_python/CSV_Data/` as `Standard.csv`, `Irregular.csv`, `Abnormal_Small.csv`, and `Abnormal_Large.csv` (or update `CSV_DIR` and the filenames at the top of each script to point to `data/telemetry/`).

---

## 12. Group 1 Roster & Contributions

| Name | Matric No. | Role & Contributions | Status |
| :--- | :---: | :--- | :---: |
| **Ooi Jiazan** | `A200032` | **Group Leader** — CoppeliaSim 3D Workcell, Lua Closed-Loop Controller, DLS IK, Watchdog, Telemetry & Repo Integration | Complete |
| **Muhammad Qayyum Haikal Bin Hateem** | `A203074` | ABB IRB 140 Specs, Standard DH, Analytical FK/IK & MATLAB Verification | Complete |
| **Nur'Ain Jasmeen Binti Jamal** | `A202511` | Python Telemetry Post-Processing, Path/Velocity/Joint Plotting & Watchdog Analysis | Complete |
| **Nur Azreen Ayuni Binti Muhamad Faizul** | `A203798` | VDA 355 EV Battery Case Study, Robot Selection, Automation Evaluation, Industry 4.0 Roadmap & Master Slide Deck | Complete |

*All technical deliverables—simulation scenes, MATLAB kinematics, Python telemetry analytics, and engineering evaluation sections—are integrated. Only final compiled PDFs in `docs/` and the Google Drive walkthrough video link remain pending for Commit 4B.*

---

## 13. References

1. ABB Robotics. 2019. *Product Specification: IRB 140 (Document ID: 3HAC041346-001)*. Västerås: ABB AB Robotics.
2. Bousdekis, A., Lepenioti, K., Apostolou, D. & Mentzas, G. 2021. A review of data-driven decision-making methods for Industry 4.0 maintenance applications. *Electronics* 10(7): 828. https://doi.org/10.3390/electronics10070828
3. Huang, Z., Shen, Y., Li, J., Fey, M. & Brecher, C. 2021. A survey on AI-driven digital twins in Industry 4.0: smart manufacturing and advanced robotics. *Sensors* 21(19): 6340. https://doi.org/10.3390/s21196340
4. Nakamura, Y. & Hanafusa, H. 1986. Inverse kinematic solutions with singularity robustness for robot manipulator control. *Journal of Dynamic Systems, Measurement, and Control* 108(3): 163–171.
5. Rohmer, E., Singh, S.P.N. & Freese, M. 2013. V-REP: A versatile and scalable robot simulation framework. *Proceedings of the 2013 IEEE/RSJ International Conference on Intelligent Robots and Systems*, pp. 1321–1326.
