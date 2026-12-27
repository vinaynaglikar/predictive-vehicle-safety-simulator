"""
Autonomous Drive Lab — 3D ADAS Simulation Console
Streamlit entry point combining deterministic SafetyEngine scenario simulation
with a 60 FPS Three.js WebGL viewport and explainable telemetry cockpit.
"""

import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from core.scenarios import (
    SCENARIO_NAMES,
    SCENARIO_DEFAULTS,
    run_deterministic_scenario,
)
from dashboard.layout import apply_custom_theme
from dashboard.cockpit import generate_autonomous_lab_cockpit_html

st.set_page_config(
    page_title="Autonomous Drive Lab | Vehicle Safety Simulation",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_custom_theme()

# =========================================================================
# SESSION STATE & SCENARIO DEFAULTS SYNC
# =========================================================================
if "selected_scenario" not in st.session_state:
    st.session_state.selected_scenario = SCENARIO_NAMES[0]

if "last_synced_scenario" not in st.session_state:
    st.session_state.last_synced_scenario = None

if "is_running" not in st.session_state:
    st.session_state.is_running = False

if "crash_triggered" not in st.session_state:
    st.session_state.crash_triggered = False

if "run_nonce" not in st.session_state:
    st.session_state.run_nonce = 0


def _sync_sidebar_to_scenario(scen_name: str):
    cfg = SCENARIO_DEFAULTS[scen_name]
    st.session_state.cfg_speed = float(cfg["speed_kmh"])
    st.session_state.cfg_dist = float(cfg["front_dist"])
    st.session_state.cfg_road = (
        "Wet (mu=0.50)" if cfg["road_condition"] == "Wet"
        else ("Slippery (mu=0.20)" if cfg["road_condition"] == "Slippery" else "Dry (mu=0.85)")
    )
    st.session_state.cfg_left_bs = bool(cfg["left_bs"])
    st.session_state.cfg_right_bs = bool(cfg["right_bs"])
    st.session_state.cfg_lane_intent = cfg["lane_intent"]
    st.session_state.crash_triggered = False


# Top Scenario Selector Strip (clearly visible below header)
top_col1, top_col2, top_col3 = st.columns([4.0, 2.0, 4.0])
with top_col1:
    selected_scenario = st.selectbox(
        "Driving scenario (select any of the 9 scenarios)",
        SCENARIO_NAMES,
        key="selected_scenario",
    )

if st.session_state.last_synced_scenario != selected_scenario:
    _sync_sidebar_to_scenario(selected_scenario)
    st.session_state.last_synced_scenario = selected_scenario
    st.session_state.is_running = False

with top_col2:
    if selected_scenario == "Camera or radar sensor failure":
        sensor_fault_mode = st.selectbox(
            "Sensor fault mode",
            ["Radar", "Camera"],
            key="cfg_fault_mode",
        )
    else:
        sensor_fault_mode = "Radar"
        st.markdown(
            "<div style='padding-top:30px; font-size:12px; color:#9CA3AF;'>"
            "Open top-left sidebar (&gt;) for parameter overrides"
            "</div>",
            unsafe_allow_html=True,
        )

# =========================================================================
# COLLAPSIBLE SIDEBAR PARAMETER OVERRIDES
# =========================================================================
with st.sidebar:
    st.markdown("### Simulation parameters")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Reset defaults", use_container_width=True, key="btn_reset_scen"):
            _sync_sidebar_to_scenario(selected_scenario)
            st.session_state.run_nonce += 1
            st.session_state.is_running = True
            st.rerun()
    with c2:
        if st.button("Simulate crash", use_container_width=True, key="btn_crash"):
            st.session_state.crash_triggered = True
            st.session_state.run_nonce += 1

    st.divider()
    speed_kmh = st.slider("Initial speed (km/h)", 20.0, 120.0, step=5.0, key="cfg_speed")
    front_dist = st.slider("Initial lead distance (m)", 15.0, 110.0, step=5.0, key="cfg_dist")

    road_cond_raw = st.selectbox(
        "Road surface",
        ["Dry (mu=0.85)", "Wet (mu=0.50)", "Slippery (mu=0.20)"],
        key="cfg_road",
    )
    road_cond = "Wet" if "Wet" in road_cond_raw else ("Slippery" if "Slippery" in road_cond_raw else "Dry")

    sensor_delay = st.slider("Sensor latency (s)", 0.02, 0.30, 0.08, 0.02, key="cfg_s_delay")
    brake_delay = st.slider("Brake actuator delay (s)", 0.05, 0.40, 0.15, 0.05, key="cfg_b_delay")

    st.divider()
    st.markdown("**Blind-spot & lane intent**")
    left_bs = st.toggle("Left blind-spot vehicle", key="cfg_left_bs")
    right_bs = st.toggle("Right blind-spot vehicle", key="cfg_right_bs")
    lane_intent = st.selectbox("Lane-change request", ["NONE", "LEFT", "RIGHT"], key="cfg_lane_intent")

    st.divider()
    cam_choice = st.selectbox("Camera view", ["Chase", "Top", "Hood"], index=0, key="cfg_cam")
    camera_mode = cam_choice.lower()
    auto_loop = st.checkbox("Loop scenario replay", value=False, key="cfg_autoloop")
    show_rays_init = st.checkbox("Show sensor rays", value=True, key="cfg_show_rays")
    show_overlays_init = st.checkbox("Show detection overlays", value=True, key="cfg_show_overlays")

    with st.expander("Simulated emergency contact", expanded=False):
        contact_name = st.text_input("Contact name", value="Sarah Connor (Family)", key="cfg_contact_name")
        contact_phone = st.text_input("Phone number", value="+1 (555) 019-2834", key="cfg_contact_phone")

# =========================================================================
# RUN DETERMINISTIC PYTHON SAFETY ENGINE SCENARIO
# =========================================================================
scenario_result = run_deterministic_scenario(
    scenario_name=selected_scenario,
    speed_kmh=speed_kmh,
    front_dist=front_dist,
    road_condition=road_cond,
    sensor_delay=sensor_delay,
    actuator_delay=brake_delay,
    left_bs_override=left_bs,
    right_bs_override=right_bs,
    lane_intent_override=lane_intent,
    sensor_fault_mode=sensor_fault_mode,
    manual_crash_at_s=4.0 if st.session_state.crash_triggered else None,
    duration_s=15.0,
)

# =========================================================================
# RENDER 60 FPS COCKPIT + TIMELINE & RESULTS PANEL
# =========================================================================
cockpit_html = generate_autonomous_lab_cockpit_html(
    scenario_result=scenario_result,
    is_running=st.session_state.is_running,
    auto_loop=auto_loop,
    camera_mode=camera_mode,
    show_rays_init=show_rays_init,
    show_overlays_init=show_overlays_init,
    contact_name=contact_name,
    contact_phone=contact_phone,
)

st.components.v1.html(cockpit_html, height=960, scrolling=False)
