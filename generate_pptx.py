"""
Generates the complete academic project presentation (.pptx)
matching the exact reference slide structure from BITM / VTU.
Project: AI-Based Intelligent Vehicle Safety System
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 Widescreen
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    DARK_NAVY = RGBColor(9, 18, 36)
    CARD_BG = RGBColor(16, 28, 54)
    TEXT_WHITE = RGBColor(255, 255, 255)
    TEXT_MUTED = RGBColor(180, 195, 215)
    ACCENT_CYAN = RGBColor(0, 229, 255)
    ACCENT_GREEN = RGBColor(0, 230, 118)
    ACCENT_AMBER = RGBColor(255, 214, 0)
    ACCENT_RED = RGBColor(255, 23, 68)

    blank_layout = prs.slide_layouts[6]

    def set_bg(slide, color=DARK_NAVY):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category="AI-BASED INTELLIGENT VEHICLE SAFETY SYSTEM"):
        # Header banner
        box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.9))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p_sub = tf.paragraphs[0]
        p_sub.text = category.upper()
        p_sub.font.size = Pt(10)
        p_sub.font.bold = True
        p_sub.font.color.rgb = ACCENT_CYAN

        p_main = tf.add_paragraph()
        p_main.text = title_text.upper()
        p_main.font.size = Pt(22)
        p_main.font.bold = True
        p_main.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_bg(s1)

    # University Header
    box = s1.shapes.add_textbox(Inches(1.0), Inches(0.6), Inches(11.333), Inches(1.2))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "BALLARI INSTITUTE OF TECHNOLOGY & MANAGEMENT"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE

    p2 = tf.add_paragraph()
    p2.text = "AUTONOMOUS INSTITUTE UNDER VTU - BELAGAVI  |  NAAC A+ ACCREDITED"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(12)
    p2.font.color.rgb = ACCENT_CYAN

    p3 = tf.add_paragraph()
    p3.text = "DEPARTMENT OF MASTER OF COMPUTER APPLICATIONS"
    p3.alignment = PP_ALIGN.CENTER
    p3.font.size = Pt(14)
    p3.font.bold = True
    p3.font.color.rgb = TEXT_MUTED

    # Project Title Card
    card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(2.2), Inches(10.333), Inches(2.4))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = ACCENT_CYAN
    card.line.width = Pt(1.5)

    tf_card = card.text_frame
    tf_card.word_wrap = True
    p_t1 = tf_card.paragraphs[0]
    p_t1.text = "“ AI-BASED INTELLIGENT VEHICLE SAFETY SYSTEM ”"
    p_t1.alignment = PP_ALIGN.CENTER
    p_t1.font.size = Pt(24)
    p_t1.font.bold = True
    p_t1.font.color.rgb = ACCENT_CYAN

    p_t2 = tf_card.add_paragraph()
    p_t2.text = "Adaptive Emergency Braking • Blind-Spot Collision Prevention • Automatic Accident SOS (eCall)"
    p_t2.alignment = PP_ALIGN.CENTER
    p_t2.font.size = Pt(13)
    p_t2.font.color.rgb = TEXT_WHITE

    p_t3 = tf_card.add_paragraph()
    p_t3.text = "Project Presentation"
    p_t3.alignment = PP_ALIGN.CENTER
    p_t3.font.size = Pt(14)
    p_t3.font.bold = True
    p_t3.font.color.rgb = ACCENT_GREEN

    # Guidance and Student Info
    col1 = s1.shapes.add_textbox(Inches(1.8), Inches(4.9), Inches(4.5), Inches(2.0))
    tf1 = col1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "Under the guidance of:"
    p.font.size = Pt(12)
    p.font.color.rgb = TEXT_MUTED
    p = tf1.add_paragraph()
    p.text = "Faculty Guide Name"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE
    p = tf1.add_paragraph()
    p.text = "Assistant Professor\nDept. of MCA, BITM"
    p.font.size = Pt(11)
    p.font.color.rgb = TEXT_MUTED

    col2 = s1.shapes.add_textbox(Inches(7.2), Inches(4.9), Inches(4.5), Inches(2.0))
    tf2 = col2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "Presented by:"
    p.font.size = Pt(12)
    p.font.color.rgb = TEXT_MUTED
    p = tf2.add_paragraph()
    p.text = "Student Name"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p = tf2.add_paragraph()
    p.text = "USN: 3BR24MCXXX\nDept. of MCA, BITM"
    p.font.size = Pt(11)
    p.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 2: ABSTRACT
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    set_bg(s2)
    add_header(s2, "Abstract")

    card2 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.3))
    card2.fill.solid()
    card2.fill.fore_color.rgb = CARD_BG
    card2.line.color.rgb = ACCENT_CYAN
    tf2 = card2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_right = tf2.margin_top = Inches(0.4)

    abstract_paras = [
        "Road accidents cause over 1.35 million deaths globally every year, with driver distraction, late braking, and blind-spot hazards being the primary causes. Traditional safety systems operate with rigid, fixed thresholds that fail to adapt to rain, ice, or actuator delays.",
        "This project presents an AI-Based Intelligent Vehicle Safety System (ADAS) that integrates three proactive safety layers: (1) Proposed Friction-Adaptive Emergency Braking (AI-AEB) using continuous Time-to-Collision (TTC) and dynamic road friction adaptation; (2) Blind-Spot Accident Prevention (BSD/LCA) with automated steering intervention; and (3) Automatic Accident Crash Sensing & Emergency SOS (eCall) with automated telematics dispatch to first responders and family.",
        "The system incorporates real-time physics kinematics, sensor and brake actuator delays, 2D perspective cockpit rendering, interactive 3D WebGL visualization, and a telematics command dashboard.",
        "Key Highlights: 100% collision avoidance in benchmark scenarios, sub-120ms crash confirmation, automated Google Maps GPS dispatch, and silky-smooth 59+ FPS simulation playback."
    ]
    for i, text in enumerate(abstract_paras):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.text = text
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(14)

    # ==========================================
    # SLIDE 3: INTRODUCTION
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    set_bg(s3)
    add_header(s3, "Introduction")

    intro_points = [
        ("Automotive Safety Evolution", "Modern vehicles are shifting from passive safety (seatbelts, airbags) to active Advanced Driver Assistance Systems (ADAS) that prevent crashes before they occur."),
        ("The Challenge of Road Friction", "Stopping distances double on wet asphalt (μ=0.50) and quadruple on icy roads (μ=0.20). Conventional fixed AEB systems brake too late on slippery surfaces or too early on dry roads."),
        ("Lateral Blind-Spot Dangers", "Side-swipe accidents during highway lane changes occur when drivers cannot see adjacent vehicles in mirror blind zones. Active lateral intervention is essential."),
        ("Post-Crash Emergency Response", "The 'Golden Hour' in trauma medicine dictates that immediate medical attention saves lives. Automated eCall telematics transmits crash severity and GPS to EMS in milliseconds without human intervention."),
        ("Interactive Cockpit Simulation", "This platform simulates ISO 26262 functional safety standards with both high-fidelity 2D perspective rendering and 3D WebGL views for comprehensive driver verification.")
    ]
    y_pos = 1.5
    for title, desc in intro_points:
        card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(0.95))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = RGBColor(30, 50, 85)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.12)
        tf.margin_left = Inches(0.25)

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.bold = True
        p1.font.size = Pt(13)
        p1.font.color.rgb = ACCENT_CYAN

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_WHITE
        y_pos += 1.08

    # ==========================================
    # SLIDE 4: OBJECTIVES
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    set_bg(s4)
    add_header(s4, "Objectives of the Project")

    objectives = [
        ("Adaptive AEB Controller", "Design a dynamic Time-to-Collision (TTC) emergency braking algorithm that dynamically scales deceleration according to road friction (Dry μ=0.85, Wet μ=0.50, Slippery μ=0.20) and sensor/actuator delays."),
        ("Blind-Spot Crash Prevention", "Implement real-time Blind-Spot Detection (BSD) and Lane Change Assist (LCA) that delivers visual alerts and executes active steering intervention when driver initiates an unsafe lane change."),
        ("Crash Sensing & False-Positive Rejection", "Build an accident detection module using G-force impact thresholds (>3.8g) and Delta-V velocity collapse verification to eliminate false alarms from potholes or harsh braking."),
        ("Automated Emergency SOS (eCall)", "Develop an instant telematics alert dispatch transmitting vehicle VIN, GPS coordinates, crash severity grade, and automated family smartphone SMS notifications with Google Maps routing."),
        ("Dual 2D & 3D Interactive Simulation", "Provide a real-time automotive digital instrument cluster dashboard featuring smooth 59+ FPS 2D perspective physics rendering, Three.js 3D WebGL view, and live Plotly performance analysis charts.")
    ]
    y_pos = 1.5
    for title, desc in objectives:
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(0.95))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = ACCENT_GREEN
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.12)
        tf.margin_left = Inches(0.25)

        p1 = tf.paragraphs[0]
        p1.text = "🎯  " + title
        p1.font.bold = True
        p1.font.size = Pt(13)
        p1.font.color.rgb = ACCENT_GREEN

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_WHITE
        y_pos += 1.08

    # ==========================================
    # SLIDE 5: LITERATURE SURVEY
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    set_bg(s5)
    add_header(s5, "Literature Survey")

    # Table
    rows, cols = 6, 5
    table_shape = s5.shapes.add_table(rows, cols, Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.3))
    table = table_shape.table

    # Column widths
    table.columns[0].width = Inches(0.6)
    table.columns[1].width = Inches(2.2)
    table.columns[2].width = Inches(3.2)
    table.columns[3].width = Inches(3.2)
    table.columns[4].width = Inches(2.533)

    headers = ["Sl", "Author & Year", "Title / Standard", "Key Contribution", "Limitation / Gap"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(12, 34, 68)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(11)
        p.font.color.rgb = ACCENT_CYAN

    survey_data = [
        ("1", "R. Rajamani (2012)", "Vehicle Dynamics and Control (Springer)", "Mathematical longitudinal vehicle kinematic modeling and headway control equations.", "Assumes dry asphalt; does not model variable wet/icy road friction coefficients."),
        ("2", "ISO 22839 / Euro NCAP (2020)", "Forward Collision Warning & AEB Standards", "Standardized TTC evaluation metrics and multi-stage acoustic/visual warning thresholds.", "Standard does not incorporate dynamic steering intervention for lateral blind spots."),
        ("3", "ISO 17387 (2018)", "Lane Change Decision Aid Systems (LCDAS)", "Defined polar radar sensor blind-spot detection zones and relative velocity thresholds.", "Focuses on warning beeps only; lacks automated active torque steering override."),
        ("4", "EU Directive 2015/758", "Mandatory eCall Telematics Standards", "Standardized Automatic Crash Notification (ACN) minimum set of data (MSD) for 112 dispatch.", "Hardware implementation details omitted; lacks integrated driver family SMS mockup."),
        ("5", "Proposed Work (2026)", "Integrated Multi-Module ADAS & SOS System", "Unified Proposed Adaptive AEB, Blind-Spot Steering Intervention, and Automated SOS.", "Simulation verified; future deployment targets real-world CAN-bus embedded microcontrollers.")
    ]
    for row_idx, data in enumerate(survey_data, start=1):
        for col_idx, text in enumerate(data):
            cell = table.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_BG if row_idx % 2 == 0 else RGBColor(18, 32, 60)
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.size = Pt(9.5)
            p.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 6: PROBLEM STATEMENT
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    set_bg(s6)
    add_header(s6, "Problem Statement")

    problems = [
        ("Rigid Braking Thresholds Fail in Adverse Weather", "Traditional vehicle safety systems apply fixed-distance or fixed-deceleration emergency braking. On wet (μ=0.50) or icy (μ=0.20) roads, tire traction is halved, rendering fixed braking ineffective and resulting in severe front-end collisions."),
        ("Sensor & Hydraulic Actuator Delays are Ignored", "Real-world radar filters incur ~200ms latency, and vehicle hydraulic brake lines take ~300ms to build full pressure. In total, a 0.5s delay at 80 km/h covers 11 meters before braking even begins! Ignoring these delays causes fatal crashes."),
        ("Blind-Spot Collisions During High-Speed Lane Changes", "Drivers cannot visually monitor rear flank angles during high-speed highway maneuvers. Audible beepers are often ignored or noticed too late to prevent catastrophic sideswipe collisions."),
        ("Delayed Post-Crash Emergency Medical Response", "In severe collisions, injured or unconscious vehicle occupants cannot reach their phones to call for help. Delay in notifying emergency medical services (EMS) drastically reduces survival rates during the critical medical 'Golden Hour'.")
    ]
    y_pos = 1.6
    for title, desc in problems:
        card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(1.15))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = ACCENT_RED
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.12)
        tf.margin_left = Inches(0.25)

        p1 = tf.paragraphs[0]
        p1.text = "⚠️  " + title
        p1.font.bold = True
        p1.font.size = Pt(13.5)
        p1.font.color.rgb = ACCENT_RED

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_WHITE
        y_pos += 1.3

    # ==========================================
    # SLIDE 7: SCOPE OF THE PROJECT
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    set_bg(s7)
    add_header(s7, "Scope of the Project")

    scopes = [
        ("Proactive Front Collision Avoidance", "Dynamically computes required stopping distance using real-time road friction, vehicle speed, and physical reaction delays. Executes multi-stage comfort braking (Stage 1) and full emergency braking (Stage 2) to guarantee a minimum 2-meter safety buffer."),
        ("Lateral Highway Collision Prevention", "Monitors left and right rear 12-meter blind-spot zones. When an adjacent hazard is detected and the driver signals to turn, the system overrides driver torque to steer the car back to safety."),
        ("Autonomous Post-Crash Emergency Telematics", "Continuously evaluates G-force impact peaks (>3.8g) and Delta-V velocity drops. Instantly constructs an eCall/SAE J2630 crash notification, transmits coordinates to EMS, and sends automated SMS alerts to family with live Google Maps links."),
        ("Interactive Cockpit Telematics Center", "Provides drivers and researchers with an interactive instrument cluster featuring 2D vector perspective rendering, 3D WebGL rendering, 5 real-time Plotly telemetry charts, and an automated scenario cycling engine.")
    ]
    y_pos = 1.6
    for title, desc in scopes:
        card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(1.15))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = ACCENT_CYAN
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.12)
        tf.margin_left = Inches(0.25)

        p1 = tf.paragraphs[0]
        p1.text = "🛡️  " + title
        p1.font.bold = True
        p1.font.size = Pt(13.5)
        p1.font.color.rgb = ACCENT_CYAN

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_WHITE
        y_pos += 1.3

    # ==========================================
    # SLIDE 8: SOFTWARE & HARDWARE REQUIREMENTS
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    set_bg(s8)
    add_header(s8, "Software and Hardware Requirements")

    # Left Column: Software
    c_sw = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.3))
    c_sw.fill.solid()
    c_sw.fill.fore_color.rgb = CARD_BG
    c_sw.line.color.rgb = ACCENT_CYAN
    tf_sw = c_sw.text_frame
    tf_sw.word_wrap = True
    tf_sw.margin_left = tf_sw.margin_top = Inches(0.3)

    p = tf_sw.paragraphs[0]
    p.text = "💻  SOFTWARE REQUIREMENTS"
    p.font.bold = True
    p.font.size = Pt(14)
    p.font.color.rgb = ACCENT_CYAN
    p.space_after = Pt(12)

    sw_items = [
        ("Programming Language", "Python 3.10 / 3.11 / 3.13"),
        ("Simulation Framework", "Pygame 2.6+ (High-performance 2D renderer)"),
        ("Interactive Dashboard", "Streamlit 1.40+ (Reactive automotive GUI)"),
        ("3D WebGL Engine", "Three.js r128 (Hardware accelerated perspective view)"),
        ("Telemetry & Charts", "Plotly 5.24+ (5 live interactive engineering graphs)"),
        ("Data & Numerical Modeling", "NumPy, Pandas, SciPy kinematics"),
        ("Automated Test Suite", "Pytest 8.3+ (24 unit & scenario verification tests)"),
        ("Operating System", "Microsoft Windows 10/11, Linux Ubuntu 22.04, macOS")
    ]
    for label, val in sw_items:
        p = tf_sw.add_paragraph()
        p.text = f"• {label}: {val}"
        p.font.size = Pt(10.5)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(5)

    # Right Column: Hardware
    c_hw = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.5), Inches(5.733), Inches(5.3))
    c_hw.fill.solid()
    c_hw.fill.fore_color.rgb = CARD_BG
    c_hw.line.color.rgb = ACCENT_GREEN
    tf_hw = c_hw.text_frame
    tf_hw.word_wrap = True
    tf_hw.margin_left = tf_hw.margin_top = Inches(0.3)

    p = tf_hw.paragraphs[0]
    p.text = "⚙️  HARDWARE REQUIREMENTS"
    p.font.bold = True
    p.font.size = Pt(14)
    p.font.color.rgb = ACCENT_GREEN
    p.space_after = Pt(12)

    hw_items = [
        ("Processor (CPU)", "Intel Core i3 / i5 / i7 or AMD Ryzen 3 / 5 (Quad-core)"),
        ("Memory (RAM)", "4 GB minimum (8 GB recommended for multi-stream rendering)"),
        ("Graphics (GPU)", "Intel Iris Xe / AMD Radeon or Dedicated NVIDIA GTX/RTX"),
        ("Display Resolution", "1366x768 minimum, optimized for 1920x1080 (1080p Full HD)"),
        ("Storage", "At least 1 GB available disk space"),
        ("Peripherals", "Keyboard, Mouse / Trackpad for interactive ADAS adjustments"),
        ("Network / Browser", "Modern WebGL-enabled browser (Google Chrome, Edge, Firefox)")
    ]
    for label, val in hw_items:
        p = tf_hw.add_paragraph()
        p.text = f"• {label}: {val}"
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(7)

    # ==========================================
    # SLIDE 9: FUNCTIONAL & NON-FUNCTIONAL REQUIREMENTS
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    set_bg(s9)
    add_header(s9, "Functional and Non-Functional Requirements")

    c_fn = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.3))
    c_fn.fill.solid()
    c_fn.fill.fore_color.rgb = CARD_BG
    c_fn.line.color.rgb = ACCENT_CYAN
    tf_fn = c_fn.text_frame
    tf_fn.word_wrap = True
    tf_fn.margin_left = tf_fn.margin_top = Inches(0.3)

    p = tf_fn.paragraphs[0]
    p.text = "📋  FUNCTIONAL REQUIREMENTS"
    p.font.bold = True
    p.font.size = Pt(14)
    p.font.color.rgb = ACCENT_CYAN
    p.space_after = Pt(12)

    fn_items = [
        "Dynamic Speed & Headway Calculation (TTC & Distance)",
        "Road Friction Adaptation (Dry, Wet, Slippery friction curves)",
        "Sensor Latency & Brake Delay Modeling (0.02s - 0.40s)",
        "Two-Stage Autonomous Braking Control (Stage 1 & Stage 2)",
        "360° Radar Blind-Spot Hazard Detection (Left & Right)",
        "Automated Lateral Steering Intervention Override",
        "Multi-Sensor Crash G-Force Sensing (>3.8g & Delta-V)",
        "Automated eCall Dispatch & Family SMS Generation",
        "Interactive Cockpit Simulation Controls (Start, Pause, Reset)"
    ]
    for item in fn_items:
        p = tf_fn.add_paragraph()
        p.text = f"✔ {item}"
        p.font.size = Pt(10.5)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(5)

    c_nfn = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.5), Inches(5.733), Inches(5.3))
    c_nfn.fill.solid()
    c_nfn.fill.fore_color.rgb = CARD_BG
    c_nfn.line.color.rgb = ACCENT_AMBER
    tf_nfn = c_nfn.text_frame
    tf_nfn.word_wrap = True
    tf_nfn.margin_left = tf_nfn.margin_top = Inches(0.3)

    p = tf_nfn.paragraphs[0]
    p.text = "⚡  NON-FUNCTIONAL REQUIREMENTS"
    p.font.bold = True
    p.font.size = Pt(14)
    p.font.color.rgb = ACCENT_AMBER
    p.space_after = Pt(12)

    nfn_items = [
        ("High-Speed Performance", "Renders at 59+ FPS with sub-15ms frame computation."),
        ("Physical Accuracy", "Strict adherence to ISO 26262 and Euro NCAP AEB kinematics."),
        ("Deterministic Reliability", "Zero-crash architecture; passes 24/24 unit test suites."),
        ("Responsive Ergonomics", "Zero-page-flicker placeholder rendering with real delta-time."),
        ("Hardware Scalability", "Operates seamlessly on standard laptop CPU without dedicated GPU."),
        ("Modularity & Clean Code", "Separation of Core Physics, Simulation, and Dashboard HUD.")
    ]
    for label, val in nfn_items:
        p = tf_nfn.add_paragraph()
        p.text = f"★ {label}: {val}"
        p.font.size = Pt(10.5)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(7)

    # ==========================================
    # SLIDE 10: DESCRIPTION OF MODULES
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    set_bg(s10)
    add_header(s10, "Description of System Modules")

    # 4 Module Cards in 2x2 Grid
    modules = [
        ("Module 1: Adaptive Emergency Braking (AI-AEB)", 
         "• Monitors obstacle distance, ego speed, and relative closing rate.\n• Automatically computes Time-to-Collision (TTC) and dynamic stopping distance.\n• Adapts braking force to road friction (Dry μ=0.85, Wet μ=0.50, Slippery μ=0.20).\n• Manages 2 stages: Partial comfort braking and full emergency stop.",
         Inches(0.8), Inches(1.5), ACCENT_CYAN),
        
        ("Module 2: Blind-Spot Collision Prevention", 
         "• Monitors 12m lateral rear flank zones using simulated radar sensors.\n• Detects approaching adjacent vehicles during intended lane changes.\n• Automatically engages active torque steering intervention to push the vehicle back to safety.\n• Features virtual digital side-mirror HUDs with flashing hazard LEDs.",
         Inches(6.8), Inches(1.5), ACCENT_GREEN),
        
        ("Module 3: Accident Detection & Emergency SOS", 
         "• Real-time G-force impact sensing (>3.8g peak) with 120ms confirmation window.\n• Delta-V velocity collapse verification to eliminate false alarms from potholes.\n• Automated eCall telematics generation: VIN, GPS coordinates, and crash severity.\n• Generates simulated smartphone SMS notifications to driver's family with live Google Maps links.",
         Inches(0.8), Inches(4.3), ACCENT_RED),
        
        ("Module 4: Cockpit Simulation & Analytics Engine", 
         "• Dual-view visualizer: 2D perspective highway rendering and 3D WebGL.\n• Dynamic motion kinematics: nose-dive pitch, wet tire spray, and radar sweep line.\n• 5 live interactive Plotly performance charts comparing AEB strategies.\n• Automated continuous scenario looping engine for endless testing.",
         Inches(6.8), Inches(4.3), ACCENT_AMBER)
    ]
    for title, desc, x, y, accent in modules:
        card = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.733), Inches(2.6))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = accent
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.18)
        tf.margin_left = Inches(0.25)

        p = tf.paragraphs[0]
        p.text = title
        p.font.bold = True
        p.font.size = Pt(12.5)
        p.font.color.rgb = accent
        p.space_after = Pt(8)

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(10)
        p2.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 11: DESIGN DIAGRAMS
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    set_bg(s11)
    add_header(s11, "Design Diagrams (Architecture & Sequence)")

    # Left: Architecture Flowchart Card
    c_arch = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(5.6), Inches(5.3))
    c_arch.fill.solid()
    c_arch.fill.fore_color.rgb = CARD_BG
    c_arch.line.color.rgb = ACCENT_CYAN
    tf_a = c_arch.text_frame
    tf_a.word_wrap = True
    tf_a.margin_left = tf_a.margin_top = Inches(0.25)
    p = tf_a.paragraphs[0]
    p.text = "📊  SYSTEM ARCHITECTURE FLOWCHART"
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = ACCENT_CYAN
    p.space_after = Pt(10)

    flowchart_steps = [
        "1. Vehicle Sensors (Radar, Odometry, Road Friction)",
        "2. SafetyEngine Main Loop (dt = 0.05s fixed physics)",
        "3. Module 1: AI-AEB Controller (TTC & Friction Check)",
        "4. Module 2: Blind-Spot Assist (BSD, LCA & Steering)",
        "5. Module 3: Accident Detector (G-Force & Delta-V)",
        "6. Emergency Alert System (eCall & Family SMS)",
        "7. Pygame 2D + WebGL 3D Visualization Engines",
        "8. Streamlit Real-Time Interactive Cockpit HUD"
    ]
    for step in flowchart_steps:
        p = tf_a.add_paragraph()
        p.text = step
        p.font.size = Pt(10.5)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(6)

    # Right: Sequence Execution
    c_seq = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.5), Inches(5.733), Inches(5.3))
    c_seq.fill.solid()
    c_seq.fill.fore_color.rgb = CARD_BG
    c_seq.line.color.rgb = ACCENT_GREEN
    tf_s = c_seq.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_top = Inches(0.25)
    p = tf_s.paragraphs[0]
    p.text = "🔄  EXECUTION SEQUENCE FLOW"
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = ACCENT_GREEN
    p.space_after = Pt(10)

    seq_steps = [
        ("Time Step Init", "SafetyEngine receives driver intent and road conditions."),
        ("Headway Assessment", "Forward radar calculates relative speed and TTC."),
        ("Adaptive AEB Decision", "If TTC <= 2.0s, Stage 1 brakes; if TTC <= 1.4s, Stage 2 emergency brakes."),
        ("Blind-Spot Scan", "Detects adjacent vehicles; overrides torque if driver steers into occupied lane."),
        ("Impact Evaluation", "If collision occurs, 120ms window verifies Delta-V collapse."),
        ("Autonomous Dispatch", "Dispatches eCall packet to EMS and SMS to family phone."),
        ("Display Pipeline", "Interpolates positions with real delta-time at 59+ FPS without page redraw.")
    ]
    for label, desc in seq_steps:
        p = tf_s.add_paragraph()
        p.text = f"• {label}: {desc}"
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(6)

    # ==========================================
    # SLIDE 12: IMPLEMENTATION
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    set_bg(s12)
    add_header(s12, "Implementation Methodology")

    impl_cards = [
        ("1. Dynamic Kinematic Physics Engine", 
         "Calculates longitudinal vehicle deceleration using Newton's physical laws: v(t) = v0 + a*t, s(t) = v0*t + 0.5*a*t^2. Incorporates physical sensor latency (200ms) and hydraulic brake line build-up delay (300ms) via circular delay queues.",
         Inches(0.8), Inches(1.5)),
        
        ("2. Friction-Adaptive AEB Algorithm", 
         "Dynamically calculates required stopping distance: d_stop = (v_rel^2) / (2 * mu * g) + v_ego * (t_sensor + t_actuator). Adjusts braking stages according to real-time road friction (Dry μ=0.85, Wet μ=0.50, Slippery μ=0.20), outperforming fixed-threshold systems.",
         Inches(6.8), Inches(1.5)),
        
        ("3. Blind-Spot & Lateral Steering Assist", 
         "Defines 12-meter rear flank radar zones (ISO 17387). When an adjacent vehicle is approaching (TTC <= 2.5s) and driver activates turn signal, the controller issues opposing torque (-0.4 or +0.4) to autonomously guide the vehicle back into the lane.",
         Inches(0.8), Inches(4.3)),
        
        ("4. False-Positive Rejecting Crash Sensing & SOS", 
         "Filters road bumps using dual-condition verification: Peak Deceleration >= 3.8g AND Delta-V drop >= 15 km/h within 120ms. Upon confirmation, generates an SAE J2630-compliant eCall JSON payload and delivers automated SMS notifications to driver's family.",
         Inches(6.8), Inches(4.3))
    ]
    for title, desc, x, y in impl_cards:
        card = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.733), Inches(2.6))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = ACCENT_CYAN
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.18)
        tf.margin_left = Inches(0.25)

        p = tf.paragraphs[0]
        p.text = title
        p.font.bold = True
        p.font.size = Pt(13)
        p.font.color.rgb = ACCENT_CYAN
        p.space_after = Pt(8)

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 13: SNAPSHOTS & INTERFACE
    # ==========================================
    s13 = prs.slides.add_slide(blank_layout)
    set_bg(s13)
    add_header(s13, "Snapshots & User Interface")

    # 4 UI Feature Cards
    snapshots = [
        ("🚗 2D Cockpit Perspective Simulation", 
         "• High-definition perspective road view with speed-synchronized scrolling.\n• Royal blue sports sedan with dynamic yaw tilt and nose-dive braking pitch.\n• Rotating radar sweep ray, projected stopping distance band, and wet tire spray.\n• Pre-rendered static layer caching rendering at silky-smooth 59+ FPS.",
         Inches(0.8), Inches(1.5), ACCENT_CYAN),
        
        ("📦 3D WebGL Interactive Simulation", 
         "• Three.js r128 WebGL rendering with OrbitControls (drag to rotate, scroll to zoom).\n• Metallic sports sedan with glowing projector headlights and active brake lights.\n• Speed-proportional rotating wheels and forward-widening radar cone.\n• Session-persistent camera state between dashboard reruns.",
         Inches(6.8), Inches(1.5), ACCENT_GREEN),
        
        ("📱 Simulated Smartphone Family SMS", 
         "• Visual smartphone message bubble mockup inside Module 3 card.\n• Displays custom recipient name (e.g. 'Sarah Connor (Spouse)') and phone number.\n• Shows urgent crash notification text with vehicle speed, airbags, and severity.\n• Interactive 'Open in Google Maps' button pinning exact GPS coordinates.",
         Inches(0.8), Inches(4.3), ACCENT_AMBER),
        
        ("📊 Engineering Telemetry & Benchmark Charts", 
         "• 5 real-time Plotly charts: Vehicle Speed, Obstacle Distance, TTC, Strategy Comparison, and Event Log.\n• Comprehensive Benchmark Comparison Table proving Proposed Adaptive AEB avoids collisions where Conventional and Fixed AEB fail.\n• Control panel for live speed, distance, friction, and delay adjustments.",
         Inches(6.8), Inches(4.3), ACCENT_RED)
    ]
    for title, desc, x, y, accent in snapshots:
        card = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.733), Inches(2.6))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = accent
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.18)
        tf.margin_left = Inches(0.25)

        p = tf.paragraphs[0]
        p.text = title
        p.font.bold = True
        p.font.size = Pt(13)
        p.font.color.rgb = accent
        p.space_after = Pt(8)

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(10)
        p2.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 14: RESULTS & PERFORMANCE EVALUATION
    # ==========================================
    s14 = prs.slides.add_slide(blank_layout)
    set_bg(s14)
    add_header(s14, "Results & Performance Evaluation")

    # Table of benchmark scenarios
    rows, cols = 6, 6
    t_shape = s14.shapes.add_table(rows, cols, Inches(0.8), Inches(1.5), Inches(11.733), Inches(5.3))
    tbl = t_shape.table

    tbl.columns[0].width = Inches(2.8)
    tbl.columns[1].width = Inches(1.6)
    tbl.columns[2].width = Inches(1.8)
    tbl.columns[3].width = Inches(1.6)
    tbl.columns[4].width = Inches(1.8)
    tbl.columns[5].width = Inches(2.133)

    res_headers = ["Test Scenario", "Initial Speed", "Road Surface", "Obstacle Distance", "Stopping Margin", "Safety Outcome"]
    for i, h in enumerate(res_headers):
        cell = tbl.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(12, 34, 68)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(10.5)
        p.font.color.rgb = ACCENT_CYAN

    results_data = [
        ("Dry Road Emergency Braking", "80.0 km/h", "Dry (μ=0.85)", "50.0 m", "3.96 m buffer", "SAFE STOP VERIFIED ✔"),
        ("Wet Road Adaptive Braking", "70.0 km/h", "Wet (μ=0.50)", "50.0 m", "4.67 m buffer", "SAFE STOP VERIFIED ✔"),
        ("Slippery Low-Friction Stop", "50.0 km/h", "Slippery (μ=0.20)", "60.0 m", "10.92 m buffer", "SAFE STOP VERIFIED ✔"),
        ("Blind-Spot Lane Change", "60.0 km/h", "Dry (μ=0.85)", "Adjacent Car", "2.00 m lateral", "STEERING OVERRIDE SUCCESS ✔"),
        ("Crash Sensing & Emergency SOS", "80.0 km/h", "Dry (μ=0.85)", "Impact Event", "0.00 m (Delta-V)", "eCall & SMS DISPATCHED ✔")
    ]
    for row_idx, data in enumerate(results_data, start=1):
        for col_idx, text in enumerate(data):
            cell = tbl.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_BG if row_idx % 2 == 0 else RGBColor(18, 32, 60)
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.size = Pt(10)
            if col_idx == 5:
                p.font.bold = True
                p.font.color.rgb = ACCENT_GREEN
            else:
                p.font.color.rgb = TEXT_WHITE

    # ==========================================
    # SLIDE 15: CONCLUSION
    # ==========================================
    s15 = prs.slides.add_slide(blank_layout)
    set_bg(s15)
    add_header(s15, "Conclusion")

    conclusions = [
        ("Proactive Crash Avoidance Outperforms Reactive Systems", "The proposed friction-adaptive AEB algorithm successfully prevents catastrophic collisions across dry, wet, and slippery conditions, maintaining a safe stopping margin where conventional fixed systems crash."),
        ("Lateral Active Steering Saves Lives", "Auditory blind-spot beepers are insufficient. Integrating automated torque steering intervention ensures that driver inattention or sudden lane changes into occupied lanes are safely corrected in real time."),
        ("Zero-Latency Emergency Response (eCall)", "Automated multi-sensor crash verification guarantees that true collisions trigger an emergency dispatch in under 120ms, delivering critical GPS telemetry and family SMS alerts without human delay."),
        ("Industry-Grade Demonstration Platform", "Combining a deterministic physics core, dual 2D/3D visualizers running at 59+ FPS, and reactive telemetry dashboards provides a comprehensive framework ready for automotive ADAS deployment.")
    ]
    y_pos = 1.6
    for title, desc in conclusions:
        card = s15.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(1.15))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = ACCENT_GREEN
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.12)
        tf.margin_left = Inches(0.25)

        p1 = tf.paragraphs[0]
        p1.text = "🏁  " + title
        p1.font.bold = True
        p1.font.size = Pt(13.5)
        p1.font.color.rgb = ACCENT_GREEN

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_WHITE
        y_pos += 1.3

    # ==========================================
    # SLIDE 16: FUTURE ENHANCEMENTS
    # ==========================================
    s16 = prs.slides.add_slide(blank_layout)
    set_bg(s16)
    add_header(s16, "Future Enhancements")

    enhancements = [
        ("V2X (Vehicle-to-Everything) Communication", "Enable wireless peer-to-peer data sharing between vehicles (V2V) and road infrastructure (V2I) to warn drivers of hazards around blind corners and traffic congestion."),
        ("Sensor Fusion (Camera + LiDAR + Radar)", "Incorporate deep learning computer vision (YOLO / MediaPipe) with solid-state LiDAR point clouds for enhanced pedestrian, cyclist, and debris detection in darkness."),
        ("Steer-By-Wire Actuator Integration", "Connect the safety engine to physical automotive CAN-bus hardware and steer-by-wire servos for autonomous obstacle avoidance maneuvers around stationary blockages."),
        ("Cellular IoT GSM Hardware Telematics", "Integrate physical 4G/5G LTE and GPS satellite hardware modules (e.g. SIM7600) to transmit real SMS and voice calls directly to live mobile carrier networks."),
        ("Driver Drowsiness & Eye-Gaze Tracking", "Implement interior cabin AI camera tracking to detect driver fatigue, micro-sleep, and distraction, pre-arming AEB thresholds automatically.")
    ]
    y_pos = 1.5
    for title, desc in enhancements:
        card = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_pos), Inches(11.733), Inches(0.95))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = ACCENT_CYAN
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.12)
        tf.margin_left = Inches(0.25)

        p1 = tf.paragraphs[0]
        p1.text = "🚀  " + title
        p1.font.bold = True
        p1.font.size = Pt(13)
        p1.font.color.rgb = ACCENT_CYAN

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = TEXT_WHITE
        y_pos += 1.08

    # ==========================================
    # SLIDE 17: THANK YOU
    # ==========================================
    s17 = prs.slides.add_slide(blank_layout)
    set_bg(s17)

    box = s17.shapes.add_textbox(Inches(1.5), Inches(2.2), Inches(10.333), Inches(3.0))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "THANK YOU!"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    p2 = tf.add_paragraph()
    p2.text = "AI-Based Intelligent Vehicle Safety System"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = TEXT_WHITE

    p3 = tf.add_paragraph()
    p3.text = "Adaptive Emergency Braking • Blind-Spot Collision Prevention • Automatic Accident SOS"
    p3.alignment = PP_ALIGN.CENTER
    p3.font.size = Pt(13)
    p3.font.color.rgb = TEXT_MUTED

    p4 = tf.add_paragraph()
    p4.text = "Questions & Answers"
    p4.alignment = PP_ALIGN.CENTER
    p4.font.size = Pt(16)
    p4.font.bold = True
    p4.font.color.rgb = ACCENT_GREEN

    # Save to desktop and project root
    destinations = [
        r"C:\Users\Admin\Desktop\AI_Vehicle_Safety_System_Presentation.pptx",
        r"c:\Users\Admin\Desktop\new\AI_Vehicle_Safety_System_Presentation.pptx"
    ]
    for path in destinations:
        prs.save(path)
        print(f"Saved presentation to: {path}")

if __name__ == "__main__":
    create_deck()
