"""Build the KKMM4833 Group 1 editable 4-speaker presentation script DOCX.

Generates presentation/KKMM4833_Group1_Speaker_Script.docx calibrated for 4 non-native
English speakers (~9:15-9:30 total at 105 wpm) in Dr. Rizauddin's direct engineering style,
plus a 1-page Q&A cheat sheet mapped to Appendices A-F.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DOCX = SCRIPT_DIR / "KKMM4833_Group1_Speaker_Script.docx"
WPM = 105.0

HEX_NAVY = "0F2942"
HEX_NAVY_MID = "1E3A5F"
HEX_ORANGE = "E85D04"
HEX_TEAL = "0E7490"
HEX_GREEN = "15803D"
HEX_BORDER = "CBD5E1"
HEX_ROW_ALT = "F1F5F9"
HEX_TINT_BLUE = "EFF6FF"
HEX_TINT_ORANGE = "FFF7ED"
HEX_TINT_GREEN = "F0FDF4"
HEX_MUTED = "475569"

C_NAVY = RGBColor(0x0F, 0x29, 0x42)
C_NAVY_MID = RGBColor(0x1E, 0x3A, 0x5F)
C_ORANGE = RGBColor(0xE8, 0x5D, 0x04)
C_TEAL = RGBColor(0x0E, 0x74, 0x90)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_MAIN = "Segoe UI"

SPEAKER_META = {
    "Jiazan": {
        "full": "Ooi Jiazan (A200032) — Leader",
        "color_hex": HEX_ORANGE,
        "tint_hex": HEX_TINT_ORANGE,
        "focus": "Title, 3D Workcell, FSM/DLS IK, Live GIF Demos (1–4) & Conclusions",
    },
    "Azreen": {
        "full": "Nur Azreen Ayuni (A203798)",
        "color_hex": HEX_TEAL,
        "tint_hex": "ECFEFF",
        "focus": "VDA 355 Case Study, Robot Selection, Evaluation & Industry 4.0",
    },
    "Qayyum": {
        "full": "Muhammad Qayyum Haikal (A203074)",
        "color_hex": HEX_NAVY_MID,
        "tint_hex": HEX_TINT_BLUE,
        "focus": "Standard DH Model, Analytical FK/IK & MATLAB vs. CoppeliaSim V4",
    },
    "Ain": {
        "full": "Nur 'Ain Jasmeen (A202511)",
        "color_hex": HEX_GREEN,
        "tint_hex": HEX_TINT_GREEN,
        "focus": "Throughput/Takt, TCP Path & Velocity Stability, Joint Envelopes",
    },
}


@dataclass(frozen=True)
class SlideScript:
    slide_no: int
    role: str
    title: str
    presenter: str
    visual_cue: str
    spoken: str


SLIDE_SCRIPTS: list[SlideScript] = [
    SlideScript(
        slide_no=1,
        role="Title",
        title="Project Title & Team Introduction",
        presenter="Jiazan",
        visual_cue="[Point to title, ABB IRB 140 close-up on right, and Group 1 roster]",
        spoken=(
            "Good morning, Prof. Madya Ir. Dr. Rizauddin, Dr. Hawa, and everyone. "
            "We are Group 1 presenting an automated adhesive dispensing cell for VDA 355 EV battery modules. "
            "It uses an ABB IRB 140 robot with optical interlock and watchdog control. "
            "Azreen will start."
        ),
    ),
    SlideScript(
        slide_no=2,
        role="Main 1 / 15",
        title="Industrial Case Study & Project Objectives",
        presenter="Azreen",
        visual_cue="[Point to Stage 2 orange box in process flow, then the 4 dimension tiles]",
        spoken=(
            "Each VDA 355 aluminum module measures 355 by 151 by 108 millimeters, with a 1,012-millimeter flange at 245 millimeters height. "
            "Before lid placement, it requires a continuous 6-millimeter bead for IP67 and IP68 sealing. "
            "This is discrete manufacturing using programmable automation, so paths update in software without re-tooling. "
            "Our four objectives cover 3D workcell modeling, kinematics, watchdog control, and Python telemetry."
        ),
    ),
    SlideScript(
        slide_no=3,
        role="Main 2 / 15",
        title="Manipulator Selection & ABB IRB 140 Specifications",
        presenter="Azreen",
        visual_cue="[Point to highlighted Articulated column in table, then annotated robot on right]",
        spoken=(
            "We compared Cartesian, SCARA, Delta, and articulated robots across six engineering criteria. "
            "We selected the 6-DOF ABB IRB 140 for high orientation flexibility and 3D workspace. "
            "It offers 6-kilogram payload, 810-millimeter reach, plus-minus 0.03-millimeter repeatability, and IP67 protection. "
            "Its spherical wrist keeps the 150-millimeter nozzle strictly vertical at 90 degrees, giving d6 equals 215 millimeters. "
            "Qayyum will now present kinematics."
        ),
    ),
    SlideScript(
        slide_no=4,
        role="Main 3 / 15",
        title="Standard DH Model & Coordinate Geometry",
        presenter="Qayyum",
        visual_cue="[Point to DH frame diagram on left, then Joint 2 and Joint 6 rows in table]",
        spoken=(
            "We modeled the ABB IRB 140 using the Standard Denavit-Hartenberg convention. "
            "Verified link lengths are d1 equals 352, a1 equals 70, a2 equals 360, and d4 equals 380 millimeters. "
            "Joint 2 includes a minus 90-degree offset for the upright zero pose. "
            "Combining the 65-millimeter flange and 150-millimeter nozzle yields d6 equals 215 millimeters. "
            "At zero angles, the tool tip sits at 665, 0, 712 millimeters."
        ),
    ),
    SlideScript(
        slide_no=5,
        role="Main 4 / 15",
        title="Forward (T0⁶) & Decoupled Inverse Kinematics",
        presenter="Qayyum",
        visual_cue="[Point to left FK card, right IK card, and green Corner 1 check box at bottom]",
        spoken=(
            "Forward kinematics multiplies A1 through A6 to compute wrist center and tool tip coordinates. "
            "Because the spherical wrist axes intersect, inverse kinematics decouples cleanly. "
            "Joints 1 to 3 solve wrist position via the Law of Cosines using the elbow-up root. "
            "For a vertical nozzle, orientation simplifies to theta-4 equals zero and theta-6 equals theta-1. "
            "Corner 1 verifies to 8.04 times 10 to the minus 14 millimeters."
        ),
    ),
    SlideScript(
        slide_no=6,
        role="Main 5 / 15",
        title="MATLAB Analytical vs. CoppeliaSim V4 Verification",
        presenter="Qayyum",
        visual_cue="[Point to top KPI strip, MATLAB Command Window, and Max |Δq| column on right]",
        spoken=(
            "We validated MATLAB analytical solutions against CoppeliaSim V4 across all four flange corners. "
            "MATLAB forward kinematics errors stay between 10 to the minus 14 and minus 13 millimeters. "
            "CoppeliaSim forward kinematics averages 0.043 millimeters error. "
            "After applying the scene's Joint 1 offset and Joint 2, 3, and 5 sign flips, all 24 joint angles match within 0.010 degrees. "
            "Jiazan will present the workcell."
        ),
    ),
    SlideScript(
        slide_no=7,
        role="Main 6 / 15",
        title="3D Conveyor-Integrated Workcell Setup",
        presenter="Jiazan",
        visual_cue="[Point to isometric cell on left, blue bead close-up on right, and bottom spec cards]",
        spoken=(
            "This is our CoppeliaSim EDU workcell. "
            "A 10-meter conveyor indexes five VDA 355 modules at 200 millimeters per second. "
            "Nominal spacing is 1.00 unit distance, equal to 700 millimeters center-to-center. "
            "An optical Station_Sensor at Y equals zero detects arrival and halts the belt. "
            "The nozzle holds a 5-millimeter standoff at Z equals 250 millimeters and draws a 6-millimeter bead parented to each module."
        ),
    ),
    SlideScript(
        slide_no=8,
        role="Main 7 / 15",
        title="Closed-Loop FSM, Jacobian DLS IK & Dual Watchdog",
        presenter="Jiazan",
        visual_cue="[Trace the 6-state FSM on left diagram, then point to orange Dual-Threshold Watchdog box]",
        spoken=(
            "The Lua controller runs a six-state finite state machine. "
            "When Station_Sensor triggers, the belt stops for a 0.25-second settle and captures the live centroid cx, cy. "
            "During dispensing, our Jacobian Damped Least Squares IK solver runs at lambda equals 0.03 with 50 iterations maximum. "
            "Between modules, a dual-threshold watchdog enforces 0.70 to 1.60 unit spacing, triggering an immediate JAM or EMPTY halt."
        ),
    ),
    SlideScript(
        slide_no=9,
        role="Main 8 / 15",
        title="Simulation Demo 1 (2.0×): Valid Production Runs",
        presenter="Jiazan",
        visual_cue="[Point to left Standard GIF, then right Irregular GIF showing dynamic centering]",
        spoken=(
            "These two-times-speed animations show both valid production runs in close-up isometric view. "
            "On the left, Scenario 1 runs uniform 1.00 unit spacing and finishes five modules in 95.25 seconds at 188.98 modules per hour. "
            "On the right, Scenario 2 tests irregular pitches from 0.75 to 1.40 unit distance. "
            "Dynamic centroid centering keeps every bead aligned, finishing in 96.00 seconds with only 0.78 percent throughput loss."
        ),
    ),
    SlideScript(
        slide_no=10,
        role="Main 9 / 15",
        title="Simulation Demo 2 (2.0×): Safety Watchdog Halts",
        presenter="Jiazan",
        visual_cue="[Point to red JAM pill on left GIF, then amber EMPTY pill on right GIF]",
        spoken=(
            "Next, we inject spacing faults on Module 3 to test watchdog safety. "
            "On the left, Scenario 3 places Module 3 at 0.58 unit distance, leaving a 50-millimeter gap. "
            "The watchdog detects a JAM after Module 2, halts the belt, and locks the robot at Home. "
            "On the right, Scenario 4 creates a 2.01 unit gap, triggering an EMPTY standby halt. "
            "Ain will present telemetry."
        ),
    ),
    SlideScript(
        slide_no=11,
        role="Main 10 / 15",
        title="Cycle Time, Takt & Production Throughput",
        presenter="Ain",
        visual_cue="[Point to bar chart on left, 4-scenario table on right, and orange caveat box at bottom]",
        spoken=(
            "We analyzed all four telemetry logs using 16 Python scripts. "
            "Mean dispensing time is identical across every module at 10.15 seconds. "
            "Standard production reaches a 19.05-second takt time and 188.98 modules per hour. "
            "Irregular valid spacing holds 187.50 modules per hour, only 0.78 percent lower. "
            "Note the caveat: Abnormal Small and Large stop after two modules, so their hourly rates are not steady-state."
        ),
    ),
    SlideScript(
        slide_no=12,
        role="Main 11 / 15",
        title="TCP Path Precision & Velocity Stability",
        presenter="Ain",
        visual_cue="[Point to top KPI bar, left X-Y trajectory plot, and right velocity plateau plot]",
        spoken=(
            "Path precision meets target geometry on every dispensed module across all four runs. "
            "Measured flange paths average 151.001 by 355.000 millimeters, within 0.001 millimeters of nominal. "
            "Vertical standoff holds Z equals 249.9999 millimeters, with maximum deviation of 0.001 millimeters. "
            "On the right, TCP speed averages 98.97 millimeters per second, with 98.53 percent inside the 95 to 105 band. "
            "Narrow 20 millimeter-per-second dips are 50-millisecond edge remainders."
        ),
    ),
    SlideScript(
        slide_no=13,
        role="Main 12 / 15",
        title="Joint Envelopes & Wrist-Singularity Margin",
        presenter="Ain",
        visual_cue="[Point to joint plots on top, PASS column in table, and green 24/24 PASS card]",
        spoken=(
            "We checked all six joint ranges across all four scenarios—24 checks total—and every check passed comfortably inside ABB limits. "
            "Joint 4 stays locked at zero degrees, and Joint 6 matches Joint 1 identically to hold nozzle orientation fixed. "
            "Importantly, Joint 5 stays between minus 66.86 and minus 63.42 degrees, maintaining at least a 63.42-degree wrist singularity margin. "
            "Azreen will now cover our evaluation."
        ),
    ),
    SlideScript(
        slide_no=14,
        role="Main 13 / 15",
        title="Automation Evaluation & Simulation Boundaries",
        presenter="Azreen",
        visual_cue="[Point to table rows, then highlight the two orange/blue boundary boxes at bottom]",
        spoken=(
            "This cell delivers repeatable throughput, sub-millimeter precision, and automated spacing safety. "
            "Key limitations are high upfront capital cost, periodic TCP and sensor calibration, and reprogramming for new module sizes. "
            "We also note two simulation boundaries. "
            "CoppeliaSim models graphical beads only, so physical trials must verify viscosity, flow rate, and curing. "
            "Similarly, factory deployment requires certified physical guarding and safety PLCs."
        ),
    ),
    SlideScript(
        slide_no=15,
        role="Main 14 / 15",
        title="Implementation Challenges & Industry 4.0 Roadmap",
        presenter="Azreen",
        visual_cue="[Point to 4 mitigations on left, then sweep across the 6 Industry 4.0 tiles on right]",
        spoken=(
            "Four industrial challenges require targeted mitigations: scheduled calibration, ROI assessment, predictive maintenance, and certified safety hardware. "
            "On the right, six Industry 4.0 upgrades prepare the cell for factory deployment. "
            "IIoT and PLC-SCADA enable live OEE tracking and traceability. "
            "Machine vision and inline flow sensors enforce zero-defect beads, while AI analytics and Digital Twins support predictive maintenance and virtual commissioning. "
            "Jiazan will conclude."
        ),
    ),
    SlideScript(
        slide_no=16,
        role="Main 15 / 15",
        title="Conclusions & Verified KPI Summary",
        presenter="Jiazan",
        visual_cue="[Point to 4 KPI tiles at top, then GitHub link in dark Q&A banner]",
        spoken=(
            "In conclusion, our automated dispensing cell meets every engineering target. "
            "MATLAB and CoppeliaSim kinematics match within 0.010 degrees. "
            "Dispensing achieves 188.98 modules per hour, 0.001-millimeter standoff accuracy, and 98.53 percent speed stability. "
            "All four spacing scenarios passed, confirming reliable JAM and EMPTY protection. "
            "All scenes, scripts, and telemetry logs are on GitHub. Thank you—we welcome your questions."
        ),
    ),
]


QA_ITEMS: list[tuple[str, str, str, str]] = [
    (
        "1. Why d6 = 215 mm, and how do MATLAB & CoppeliaSim agree within 0.010°?",
        "d6 sums the verified 65 mm ABB IRB 140 wrist flange and the 150 mm vertical dispensing nozzle (215.0 mm total). "
        "Reconciling CoppeliaSim's J1 origin offset (+69.0, 0.0, −77.1) mm and inverted J2/J3/J5 pitch signs aligns all 24 corner joint angles within 0.010°.",
        "Qayyum",
        "Main 5 (S6), App. C (S19), App. E–F (S21–22)",
    ),
    (
        "2. How do you guarantee wrist-singularity avoidance?",
        "Online inverse kinematics uses a custom 6-DOF Damped Least Squares Jacobian solver (λ = 0.03) that stays numerically stable near singularities. "
        "Across all four scenarios, Joint 5 stays within [−66.86°, −63.42°], preserving at least a 63.42° safety margin away from the J5 = 0° wrist singularity.",
        "Jiazan / Ain",
        "Main 7 (S8), Main 12 (S13)",
    ),
    (
        "3. What causes the narrow 20 mm/s dips on the velocity plot?",
        "At a 50 ms simulation timestep and 100 mm/s dispense speed, each step advances 5 mm, so the 151 mm transverse edges leave a 1 mm final remainder (30 × 5 mm + 1 mm). "
        "Covering that 1 mm remainder over 0.05 s logs 20 mm/s; overall, 98.53% of samples remain strictly inside the 95–105 mm/s band.",
        "Ain",
        "Main 11 (S12), App. D (S20)",
    ),
    (
        "4. Why does Abnormal_Small show 196.72 mod/hr—higher than Standard?",
        "Abnormal_Small halts on a JAM fault at 36.60 s after only two modules, skipping the trailing end-of-batch conveyor scan that Standard completes after Module 5. "
        "Its 196.72 mod/hr figure is an extrapolated short-batch value, not steady-state 5-module production capacity (188.98 mod/hr).",
        "Ain",
        "Main 10 (S11)",
    ),
    (
        "5. Can this simulation deploy directly onto a factory floor?",
        "No—CoppeliaSim models graphical bead geometry and software spacing checks only, without adhesive rheology or curing physics. "
        "Factory deployment requires physical pilot trials for viscosity, flow rate, and IP67/IP68 bond strength, plus certified fencing, light curtains, E-stops, and safety PLCs.",
        "Azreen",
        "Main 13 (S14), Main 14 (S15)",
    ),
    (
        "6. Why embed 2.0× GIFs instead of running live CoppeliaSim or MP4s?",
        "Embedded 2.0× GIFs guarantee instant, lag-free offline playback directly inside PowerPoint without codec errors or scene-loading delays during a strict 10-minute slot. "
        "Full-duration 1.0× real-time MP4 walkthrough recordings are archived locally and on Google Drive on standby if you wish to inspect real-time speed.",
        "Jiazan",
        "Main 8–9 (S9–10)",
    ),
]


# ---------------------------------------------------------------------------
# Word XML Helpers
# ---------------------------------------------------------------------------
def word_count(text: str) -> int:
    return len(text.split())


def fmt_mmss(seconds: float) -> str:
    s = int(round(seconds))
    return f"{s // 60}:{s % 60:02d}"


def set_cell_shading(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn("w:shd")):
        tcPr.remove(existing)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top: int = 70, bottom: int = 70, left: int = 110, right: int = 110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(existing)
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color: str = HEX_BORDER, sz: int = 4) -> None:
    tblPr = table._tbl.tblPr
    for existing in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(existing)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_page_number_fields(paragraph) -> None:
    """Insert 'Page X of Y' using native Word fields."""
    def _field(name: str):
        r1 = paragraph.add_run()
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(8.5)
        r1.font.color.rgb = C_MUTED
        fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
        r1._r.append(fld1)

        r2 = paragraph.add_run()
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = C_MUTED
        instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {name} </w:instrText>')
        r2._r.append(instr)

        r3 = paragraph.add_run()
        r3.font.name = FONT_MAIN
        r3.font.size = Pt(8.5)
        r3.font.color.rgb = C_MUTED
        fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
        r3._r.append(fld2)

        r4 = paragraph.add_run()
        r4.font.name = FONT_MAIN
        r4.font.size = Pt(8.5)
        r4.font.color.rgb = C_MUTED
        fld3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
        r4._r.append(fld3)

    r_pre = paragraph.add_run("KKMM4833 Group 1 — Speaker Script & Q&A Cheat Sheet   |   Page ")
    r_pre.font.name = FONT_MAIN
    r_pre.font.size = Pt(8.5)
    r_pre.font.color.rgb = C_MUTED
    _field("PAGE")
    r_mid = paragraph.add_run(" of ")
    r_mid.font.name = FONT_MAIN
    r_mid.font.size = Pt(8.5)
    r_mid.font.color.rgb = C_MUTED
    _field("NUMPAGES")


def add_section_heading(doc: Document, text: str, space_before: float = 10.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(4.0)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="2" w:color="{HEX_ORANGE}"/></w:pBdr>'
    )
    pPr.append(pBdr)
    r = p.add_run(text)
    r.font.name = FONT_MAIN
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = C_NAVY


def set_col_widths(table, widths_in: list[float]) -> None:
    table.autofit = False
    for row in table.rows:
        for j, w in enumerate(widths_in):
            row.cells[j].width = Inches(w)


# ---------------------------------------------------------------------------
# Document Builder
# ---------------------------------------------------------------------------
def build_document() -> dict:
    doc = Document()

    # Configure A4 page & print-friendly margins (usable width ≈ 7.07 in)
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Inches(0.48)
    sec.bottom_margin = Inches(0.48)
    sec.left_margin = Inches(0.60)
    sec.right_margin = Inches(0.60)
    sec.different_first_page_header_footer = False

    # Base Normal style
    normal = doc.styles["Normal"]
    normal.font.name = FONT_MAIN
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = C_TEXT

    # Running Header & Footer
    hdr_p = sec.header.paragraphs[0]
    hdr_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hdr_p.add_run("KKMM4833 Manufacturing Automation — Group 1  |  ABB IRB 140 VDA 355 Adhesive Dispensing")
    hr.font.name = FONT_MAIN
    hr.font.size = Pt(8.5)
    hr.font.color.rgb = C_MUTED

    ftr_p = sec.footer.paragraphs[0]
    ftr_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_fields(ftr_p)

    # Pre-compute per-slide and per-speaker statistics
    slide_stats = []
    speaker_totals: dict[str, dict] = {
        k: {"slides": [], "words": 0, "sec": 0.0} for k in ("Jiazan", "Azreen", "Qayyum", "Ain")
    }
    total_words = 0
    for s in SLIDE_SCRIPTS:
        wc = word_count(s.spoken)
        dur = wc / WPM * 60.0
        slide_stats.append((s, wc, dur))
        speaker_totals[s.presenter]["slides"].append(s.slide_no)
        speaker_totals[s.presenter]["words"] += wc
        speaker_totals[s.presenter]["sec"] += dur
        total_words += wc
    total_sec = total_words / WPM * 60.0

    # =========================================================================
    # PAGE 1 — TIMING PLAN & DELIVERY QUICK-GUIDE
    # =========================================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    bcell.width = Inches(7.07)
    set_cell_shading(bcell, HEX_NAVY)
    set_cell_margins(bcell, top=85, bottom=85, left=150, right=150)
    bp1 = bcell.paragraphs[0]
    bp1.paragraph_format.space_after = Pt(2)
    r_kicker = bp1.add_run("UKM · FKAB · KKMM4833 MANUFACTURING AUTOMATION — GROUP 1")
    r_kicker.font.name = FONT_MAIN
    r_kicker.font.size = Pt(9.0)
    r_kicker.font.bold = True
    r_kicker.font.color.rgb = RGBColor(0xFD, 0xBA, 0x74)

    bp2 = bcell.add_paragraph()
    bp2.paragraph_format.space_after = Pt(3)
    r_title = bp2.add_run("10-Minute Presentation Speaker Script & Q&A Cheat Sheet")
    r_title.font.name = FONT_MAIN
    r_title.font.size = Pt(16.5)
    r_title.font.bold = True
    r_title.font.color.rgb = C_WHITE

    bp3 = bcell.add_paragraph()
    bp3.paragraph_format.space_after = Pt(0)
    r_sub = bp3.add_run(
        "Automated Conveyor-Integrated Adhesive Dispensing for VDA 355 EV Battery Modules (ABB IRB 140)  |  "
        "Lecturers: Prof. Madya Ir. Dr. Rizauddin bin Ramli & Dr. Hawa binti Hishamuddin"
    )
    r_sub.font.name = FONT_MAIN
    r_sub.font.size = Pt(8.8)
    r_sub.font.color.rgb = RGBColor(0xBA, 0xE6, 0xFD)

    # Compact Presentation Parameters Strip
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(2)
    p_sp.paragraph_format.space_after = Pt(2)

    meta_tbl = doc.add_table(rows=1, cols=4)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta_tbl, HEX_BORDER, sz=4)
    meta_vals = [
        ("Deck Structure", "22 Slides\nTitle + 15 Main + App. A–F"),
        ("Time Budget", "10 min Talk + 5 min Q&A\nTarget: 9:15–9:30 spoken"),
        ("Calibrated Script", f"{total_words} words @ 105 wpm\nEst. {fmt_mmss(total_sec)} (+{max(0, 600 - int(round(total_sec)))} s buffer)"),
        ("Delivery Style", "Direct Engineering\nShort sentences, no fluff"),
    ]
    for j, (k, v) in enumerate(meta_vals):
        c = meta_tbl.cell(0, j)
        set_cell_shading(c, HEX_TINT_BLUE)
        set_cell_margins(c, top=48, bottom=48, left=80, right=80)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        rk = p.add_run(k.upper())
        rk.font.name = FONT_MAIN
        rk.font.size = Pt(8.0)
        rk.font.bold = True
        rk.font.color.rgb = C_TEAL
        p2 = c.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_after = Pt(0)
        rv = p2.add_run(v)
        rv.font.name = FONT_MAIN
        rv.font.size = Pt(9.2)
        rv.font.bold = True
        rv.font.color.rgb = C_NAVY
    set_col_widths(meta_tbl, [1.77, 1.77, 1.77, 1.76])

    # Speaker Time Allocation Table
    add_section_heading(doc, "1. Speaker Time Allocation & Slide Ownership", space_before=5.0)
    alloc = doc.add_table(rows=6, cols=5)
    alloc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(alloc, HEX_BORDER, sz=4)
    alloc_headers = ["Presenter", "Assigned Slides", "Words", "Target @ 105 wpm", "Primary Technical Focus"]
    for j, h in enumerate(alloc_headers):
        c = alloc.cell(0, j)
        set_cell_shading(c, HEX_NAVY)
        set_cell_margins(c, top=45, bottom=45, left=75, right=75)
        c.vertical_anchor = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (1, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.font.name = FONT_MAIN
        r.font.size = Pt(9.2)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    slide_ranges = {
        "Jiazan": "S1, S7–10, S16 (6)",
        "Azreen": "S2–3, S14–15 (4)",
        "Qayyum": "S4–6 (3)",
        "Ain": "S11–13 (3)",
    }
    for row_idx, sp in enumerate(("Jiazan", "Azreen", "Qayyum", "Ain"), start=1):
        info = SPEAKER_META[sp]
        st = speaker_totals[sp]
        bg = "FFFFFF" if row_idx % 2 == 1 else HEX_ROW_ALT
        vals = [
            info["full"],
            slide_ranges[sp],
            str(st["words"]),
            f"{fmt_mmss(st['sec'])} ({int(round(st['sec']))} s)",
            info["focus"],
        ]
        for j, val in enumerate(vals):
            c = alloc.cell(row_idx, j)
            set_cell_shading(c, info["tint_hex"] if j == 0 else bg)
            set_cell_margins(c, top=38, bottom=38, left=75, right=75)
            c.vertical_anchor = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (1, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(9.0)
            r.font.bold = j in (0, 3)
            r.font.color.rgb = C_NAVY if j == 0 else C_TEXT

    # Total row
    tot_vals = [
        "TOTAL (All 4 Speakers)",
        "S1–S16 (16 slides)",
        str(total_words),
        f"{fmt_mmss(total_sec)} ({int(round(total_sec))} s)",
        f"Leaves ~{max(0, 600 - int(round(total_sec)))} s handoff buffer inside strict 10:00 limit",
    ]
    for j, val in enumerate(tot_vals):
        c = alloc.cell(5, j)
        set_cell_shading(c, HEX_TINT_GREEN)
        set_cell_margins(c, top=42, bottom=42, left=75, right=75)
        c.vertical_anchor = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (1, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(val)
        r.font.name = FONT_MAIN
        r.font.size = Pt(9.2)
        r.font.bold = True
        r.font.color.rgb = C_GREEN if j in (0, 2, 3) else C_NAVY
    set_col_widths(alloc, [1.82, 1.15, 0.58, 1.12, 2.40])

    # 4 Delivery Reminders
    add_section_heading(doc, "2. Delivery Reminders (Straight-to-the-Point Engineering Style)", space_before=5.0)
    reminders = [
        ("Steady 105 wpm Pace: ", "Pause 1 second at every full stop. Do not rush technical numbers—clear pronunciation beats speed."),
        ("Point, Don't Read Tables or Equations: ", "Gesture to the GIFs, plots, and KPI tiles. On Slides 4–5, state the method and move straight to the verified accuracy numbers."),
        ("3-Second Speaker Handoffs: ", "Stand ready before your turn. Keep transitions to the single written handoff sentence so total time stays under 10:00."),
        ("Use Backup Slides A–F in Q&A: ", "If Dr. Rizauddin asks for full matrices, hierarchy trees, or extra plots, jump directly to Appendices A–F rather than explaining from memory."),
    ]
    for lead, body in reminders:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1.0)
        p.paragraph_format.space_after = Pt(1.8)
        p.paragraph_format.left_indent = Inches(0.18)
        p.paragraph_format.first_line_indent = Inches(-0.14)
        rb = p.add_run("▪  ")
        rb.font.name = FONT_MAIN
        rb.font.size = Pt(9.0)
        rb.font.color.rgb = C_ORANGE
        rl = p.add_run(lead)
        rl.font.name = FONT_MAIN
        rl.font.size = Pt(9.0)
        rl.font.bold = True
        rl.font.color.rgb = C_NAVY
        rt = p.add_run(body)
        rt.font.name = FONT_MAIN
        rt.font.size = Pt(9.0)
        rt.font.color.rgb = C_TEXT

    # Phonetic Pronunciation Quick-Guide
    add_section_heading(doc, "3. Key Technical Term Pronunciation Cues", space_before=5.0)
    pron_tbl = doc.add_table(rows=4, cols=4)
    pron_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(pron_tbl, HEX_BORDER, sz=4)
    pron_pairs = [
        ("Denavit–Hartenberg", "DEN-uh-vit HAR-ten-berg", "Damped Least Squares", "dampt leest skwairz"),
        ("Takt (time)", "tahkt (rhymes with 'fact')", "Rheology", "ree-OL-uh-jee"),
        ("Singularity", "sing-gyoo-LAIR-uh-tee", "CoppeliaSim", "koh-PEE-lee-uh-sim"),
        ("Kinematics", "kin-uh-MAT-iks", "Articulated", "ar-TIK-yoo-lay-tid"),
    ]
    for i, (t1, p1, t2, p2) in enumerate(pron_pairs):
        bg = "FFFFFF" if i % 2 == 0 else HEX_ROW_ALT
        vals = [t1, p1, t2, p2]
        for j, val in enumerate(vals):
            c = pron_tbl.cell(i, j)
            set_cell_shading(c, bg)
            set_cell_margins(c, top=32, bottom=32, left=75, right=75)
            p = c.paragraphs[0]
            r = p.add_run(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(8.8)
            r.font.bold = j in (0, 2)
            r.font.italic = j in (1, 3)
            r.font.color.rgb = C_NAVY if j in (0, 2) else C_MUTED
    set_col_widths(pron_tbl, [1.55, 1.98, 1.55, 1.99])

    # =========================================================================
    # PAGES 2–5 — SLIDE-BY-SLIDE SPOKEN SCRIPT (SLIDES 1–16, 4 PER PAGE)
    # =========================================================================
    doc.add_page_break()
    add_section_heading(doc, "Slide-by-Slide Spoken Script (Slide 1 Title — Slide 16 Main 15)", space_before=0.0)

    for idx, (s, wc, dur) in enumerate(slide_stats):
        if idx > 0 and idx % 4 == 0:
            doc.add_page_break()

        meta = SPEAKER_META[s.presenter]
        card = doc.add_table(rows=3, cols=3)
        card.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(card, HEX_BORDER, sz=6)

        # Row 0: Slide header bar
        r0 = card.rows[0]
        prevent_row_split(r0)
        c00, c01, c02 = r0.cells
        set_cell_shading(c00, HEX_NAVY)
        set_cell_shading(c01, meta["color_hex"])
        set_cell_shading(c02, HEX_NAVY_MID)
        for c in (c00, c01, c02):
            set_cell_margins(c, top=55, bottom=55, left=95, right=95)
            c.vertical_anchor = WD_ALIGN_VERTICAL.CENTER

        p00 = c00.paragraphs[0]
        p00.paragraph_format.space_after = Pt(0)
        rt = p00.add_run(f"Slide {s.slide_no} ({s.role})  —  {s.title}")
        rt.font.name = FONT_MAIN
        rt.font.size = Pt(9.6)
        rt.font.bold = True
        rt.font.color.rgb = C_WHITE

        p01 = c01.paragraphs[0]
        p01.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p01.paragraph_format.space_after = Pt(0)
        rs = p01.add_run(s.presenter.upper())
        rs.font.name = FONT_MAIN
        rs.font.size = Pt(9.0)
        rs.font.bold = True
        rs.font.color.rgb = C_WHITE

        p02 = c02.paragraphs[0]
        p02.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p02.paragraph_format.space_after = Pt(0)
        rw = p02.add_run(f"{wc} words · {int(round(dur))} s")
        rw.font.name = FONT_MAIN
        rw.font.size = Pt(8.8)
        rw.font.bold = True
        rw.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

        # Row 1: Visual Cue (merged across 3 cols)
        r1 = card.rows[1]
        prevent_row_split(r1)
        c1 = r1.cells[0].merge(r1.cells[2])
        set_cell_shading(c1, meta["tint_hex"])
        set_cell_margins(c1, top=42, bottom=42, left=105, right=105)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        rlbl = p1.add_run("Visual Cue: ")
        rlbl.font.name = FONT_MAIN
        rlbl.font.size = Pt(8.8)
        rlbl.font.bold = True
        rlbl.font.color.rgb = C_NAVY
        rcue = p1.add_run(s.visual_cue)
        rcue.font.name = FONT_MAIN
        rcue.font.size = Pt(8.8)
        rcue.font.italic = True
        rcue.font.color.rgb = C_MUTED

        # Row 2: Exact Spoken Script (merged across 3 cols)
        r2 = card.rows[2]
        prevent_row_split(r2)
        c2 = r2.cells[0].merge(r2.cells[2])
        set_cell_shading(c2, "FFFFFF")
        set_cell_margins(c2, top=60, bottom=65, left=105, right=105)
        p2 = c2.paragraphs[0]
        p2.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.line_spacing = 1.15
        rtxt = p2.add_run(s.spoken)
        rtxt.font.name = FONT_MAIN
        rtxt.font.size = Pt(9.8)
        rtxt.font.color.rgb = C_TEXT

        set_col_widths(card, [4.62, 1.10, 1.35])

        # Small spacer between cards (skip trailing spacer right before page break)
        if idx % 4 != 3 and idx < len(slide_stats) - 1:
            sp_p = doc.add_paragraph()
            sp_p.paragraph_format.space_before = Pt(0)
            sp_p.paragraph_format.space_after = Pt(4.0)

    # =========================================================================
    # FINAL PAGE — 1-PAGE DR. RIZAUDDIN Q&A CHEAT SHEET (APPENDICES A–F)
    # =========================================================================
    doc.add_page_break()

    qa_banner = doc.add_table(rows=1, cols=1)
    qa_banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    qbc = qa_banner.cell(0, 0)
    qbc.width = Inches(7.07)
    set_cell_shading(qbc, HEX_NAVY)
    set_cell_margins(qbc, top=100, bottom=100, left=150, right=150)
    qp1 = qbc.paragraphs[0]
    qp1.paragraph_format.space_after = Pt(2)
    rq1 = qp1.add_run("5-Minute Q&A Cheat Sheet — Anticipated Engineering Questions (Dr. Rizauddin)")
    rq1.font.name = FONT_MAIN
    rq1.font.size = Pt(13.0)
    rq1.font.bold = True
    rq1.font.color.rgb = C_WHITE
    qp2 = qbc.add_paragraph()
    qp2.paragraph_format.space_after = Pt(0)
    rq2 = qp2.add_run(
        "Direct 2-sentence answers mapped to exact main & backup slides (Appendices A–F). Jump straight to the listed slide when responding."
    )
    rq2.font.name = FONT_MAIN
    rq2.font.size = Pt(8.8)
    rq2.font.color.rgb = RGBColor(0xBA, 0xE6, 0xFD)

    sp_q = doc.add_paragraph()
    sp_q.paragraph_format.space_before = Pt(3)
    sp_q.paragraph_format.space_after = Pt(3)

    qa_tbl = doc.add_table(rows=len(QA_ITEMS) + 1, cols=3)
    qa_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(qa_tbl, HEX_BORDER, sz=4)
    q_headers = ["Anticipated Question", "Concise 2-Sentence Engineering Answer", "Lead & Slide Ref."]
    for j, h in enumerate(q_headers):
        c = qa_tbl.cell(0, j)
        set_cell_shading(c, HEX_TEAL)
        set_cell_margins(c, top=65, bottom=65, left=85, right=85)
        c.vertical_anchor = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 2 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.font.name = FONT_MAIN
        r.font.size = Pt(9.2)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for idx, (q, ans, lead, ref) in enumerate(QA_ITEMS, start=1):
        row = qa_tbl.rows[idx]
        prevent_row_split(row)
        bg = "FFFFFF" if idx % 2 == 1 else HEX_ROW_ALT
        vals = [q, ans, f"{lead}\n{ref}"]
        for j, val in enumerate(vals):
            c = row.cells[j]
            set_cell_shading(c, HEX_TINT_BLUE if j == 2 else bg)
            set_cell_margins(c, top=48, bottom=48, left=80, right=80)
            c.vertical_anchor = WD_ALIGN_VERTICAL.TOP
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.10
            if j == 2:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r1 = p.add_run(lead + "\n")
                r1.font.name = FONT_MAIN
                r1.font.size = Pt(8.8)
                r1.font.bold = True
                r1.font.color.rgb = C_NAVY
                r2 = p.add_run(ref)
                r2.font.name = FONT_MAIN
                r2.font.size = Pt(8.2)
                r2.font.color.rgb = C_TEAL
            else:
                r = p.add_run(val)
                r.font.name = FONT_MAIN
                r.font.size = Pt(8.7)
                r.font.bold = j == 0
                r.font.color.rgb = C_NAVY if j == 0 else C_TEXT
    set_col_widths(qa_tbl, [1.85, 3.87, 1.35])

    # Compact Backup Slide Quick-Index Strip at Bottom of Q&A Page
    sp_q2 = doc.add_paragraph()
    sp_q2.paragraph_format.space_before = Pt(6)
    sp_q2.paragraph_format.space_after = Pt(2)

    idx_tbl = doc.add_table(rows=2, cols=3)
    idx_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(idx_tbl, HEX_BORDER, sz=4)
    app_cards = [
        ("App. A (S17)", "Multi-view standoff & front robot profile"),
        ("App. B (S18)", "Scene hierarchy & JAM/EMPTY snapshots"),
        ("App. C (S19)", "Full 4-corner joint & Sim FK matrix"),
        ("App. D (S20)", "Extra telemetry, 20 mm/s note & refs"),
        ("App. E (S21)", "Full DH transforms A₁–A₆ & T₀³ chain"),
        ("App. F (S22)", "Full decoupled IK algebra & Corner 1"),
    ]
    for i, (ak, av) in enumerate(app_cards):
        r_i, c_i = divmod(i, 3)
        c = idx_tbl.cell(r_i, c_i)
        set_cell_shading(c, HEX_TINT_ORANGE if r_i == 1 else HEX_ROW_ALT)
        set_cell_margins(c, top=48, bottom=48, left=75, right=75)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        rk = p.add_run(f"{ak}: ")
        rk.font.name = FONT_MAIN
        rk.font.size = Pt(8.4)
        rk.font.bold = True
        rk.font.color.rgb = C_NAVY
        rv = p.add_run(av)
        rv.font.name = FONT_MAIN
        rv.font.size = Pt(8.4)
        rv.font.color.rgb = C_TEXT
    set_col_widths(idx_tbl, [2.36, 2.36, 2.35])

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))

    return {
        "slide_stats": slide_stats,
        "speaker_totals": speaker_totals,
        "total_words": total_words,
        "total_sec": total_sec,
    }


def main() -> None:
    stats = build_document()
    size_kb = OUT_DOCX.stat().st_size / 1024.0
    print(f"Built {OUT_DOCX} ({size_kb:.1f} KB)\n")

    print("=== PER-SLIDE WORD COUNT & TIMING (@ 105 WPM) ===")
    print(f"{'Slide':<7} {'Role':<12} {'Presenter':<9} {'Words':>6} {'Est. Time':>10}")
    print("-" * 48)
    for s, wc, dur in stats["slide_stats"]:
        print(f"S{s.slide_no:<6} {s.role:<12} {s.presenter:<9} {wc:>6} {int(round(dur)):>7} s")
    print("-" * 48)
    print(
        f"{'TOTAL':<30} {stats['total_words']:>6} "
        f"{fmt_mmss(stats['total_sec']):>9} ({int(round(stats['total_sec']))} s)\n"
    )

    print("=== PER-SPEAKER SUMMARY (@ 105 WPM) ===")
    print(f"{'Presenter':<10} {'Slides':<18} {'Words':>6} {'Target Time':>14}")
    print("-" * 52)
    for sp in ("Jiazan", "Azreen", "Qayyum", "Ain"):
        st = stats["speaker_totals"][sp]
        sl_str = ",".join(f"S{n}" for n in st["slides"])
        print(f"{sp:<10} {sl_str:<18} {st['words']:>6} {fmt_mmss(st['sec']):>7} ({int(round(st['sec'])):>3} s)")
    print("-" * 52)
    print(
        f"{'OVERALL':<10} {'S1-S16 (16)':<18} {stats['total_words']:>6} "
        f"{fmt_mmss(stats['total_sec']):>7} ({int(round(stats['total_sec'])):>3} s)"
    )


if __name__ == "__main__":
    main()
