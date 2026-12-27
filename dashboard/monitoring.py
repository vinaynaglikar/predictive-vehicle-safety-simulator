"""
Live Safety Monitoring Cards & Automotive Telemetry HUD Panels
Accurately displays all three safety modules on the right side:
- Module 1: Adaptive Emergency Braking (AI-AEB)
- Module 2: Blind-Spot Accident Prevention (BSD, LCA & Steering Intervention)
- Module 3: Accident Detection and Emergency Alert (Crash sensing, GPS, SOS & Event History)
"""

from typing import Dict, Any, List
import streamlit as st
from config.settings import COLORS, DEFAULT_LATITUDE, DEFAULT_LONGITUDE


def render_aeb_card(aeb: Dict[str, Any], ego: Dict[str, Any], obs: Dict[str, Any]):
    """Renders Module 1: Adaptive Emergency Braking (AI-AEB)."""
    ttc = aeb["ttc"]
    ttc_disp = f"{ttc:.1f} s" if ttc < 90 else ">10 s"

    is_danger = aeb["warning_level"] in ["CRITICAL", "COLLISION_OCCURRED"]
    is_warn = aeb["warning_level"] in ["WARNING", "FCW_ALERT"]

    # Gauge color and risk text
    if is_danger:
        gauge_color = "#FF1744"
        risk_text = "HIGH"
        status_dot = '<span class="status-dot-red"></span>'
        main_badge = '<span style="color:#FF1744; font-weight:800; font-size:12px;">CRITICAL</span>'
    elif is_warn:
        gauge_color = "#FFD600"
        risk_text = "MED"
        status_dot = '<span class="status-dot-amber"></span>'
        main_badge = '<span style="color:#FFD600; font-weight:800; font-size:12px;">WARNING</span>'
    else:
        gauge_color = "#00E676"
        risk_text = "LOW"
        status_dot = '<span class="status-dot-green"></span>'
        main_badge = '<span style="color:#00E676; font-weight:800; font-size:12px;">SAFE</span>'

    # Braking activation status line
    if aeb["braking_active"]:
        brake_line = f'<span style="color:#FF1744; font-weight:700;">&#9888; Braking: {aeb["braking_stage"]}</span>'
    else:
        brake_line = '<span style="color:#00E676; font-weight:600;">&#10004; Braking: Not Required</span>'

    st.markdown(
        f"""
        <div class="adas-panel">
            <div class="adas-panel-title">
                <span>&#128663; Adaptive Emergency Braking (AI-AEB)</span>
                {status_dot}
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="flex:1.2; padding-right:8px;">
                    <div class="metric-line"><span>Vehicle Speed</span> <b>: {ego['speed_kmh']:.0f} km/h</b></div>
                    <div class="metric-line"><span>Obstacle Distance</span> <b>: {obs['distance']:.0f} m</b></div>
                    <div class="metric-line"><span>Relative Speed</span> <b>: {abs(aeb['relative_speed'] * 3.6):.0f} km/h</b></div>
                    <div class="metric-line"><span>TTC</span> <b style="color:{gauge_color};">: {ttc_disp}</b></div>
                    <div class="metric-line"><span>Stopping Distance</span> <b>: {aeb.get('required_stopping_distance', 42.0):.0f} m</b></div>
                </div>
                <div style="flex:0.8; text-align:center;">
                    <div class="gauge-circle" style="border-color: {gauge_color}; border-bottom-color: transparent;">
                        {main_badge}
                        <div class="gauge-subtext">Collision Risk</div>
                        <div style="font-size:11px; font-weight:800; color:{gauge_color};">{risk_text}</div>
                    </div>
                </div>
            </div>
            <div style="margin-top:6px; padding-top:4px; border-top:1px solid #14243F; font-size:11px; text-align:center;">
                {brake_line}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_blindspot_card(bsd: Dict[str, Any]):
    """Renders Module 2: Blind-Spot Accident Prevention."""
    left_stat = bsd["left_blind_spot"]
    right_stat = bsd["right_blind_spot"]

    left_color = "#FF1744" if left_stat != "CLEAR" else "#00E676"
    right_color = "#FF1744" if right_stat != "CLEAR" else "#00E676"

    # Approaching speed
    approaching_speed_kmh = 70.0

    # Lane change request
    lane_req = bsd.get("driver_intent", "NONE")

    # Unsafe lane change warning
    if bsd["unsafe_lane_change"]:
        warning_str = '<span style="color:#FF1744; font-weight:700;">&#9888; PROHIBITED</span>'
    elif lane_req != "NONE":
        warning_str = '<span style="color:#00E676; font-weight:700;">&#10004; PERMITTED</span>'
    else:
        warning_str = '<span style="color:#8A99AD;">NONE</span>'

    # Steering intervention status
    if bsd.get("steering_intervention_active", False):
        steer_str = '<span style="color:#FF1744; font-weight:700;">ACTIVE (Nudge)</span>'
    else:
        steer_str = '<span style="color:#00E676; font-weight:600;">Standby</span>'

    has_hazard = bsd["left_vehicle_present"] or bsd["right_vehicle_present"] or bsd["unsafe_lane_change"]
    dot_color = '<span class="status-dot-amber"></span>' if has_hazard else '<span class="status-dot-green"></span>'

    st.markdown(
        f"""
        <div class="adas-panel">
            <div class="adas-panel-title">
                <span>&#128065; Blind-Spot Accident Prevention</span>
                {dot_color}
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="flex:1.2; padding-right:8px;">
                    <div class="metric-line"><span>Left Blind Spot</span> <b style="color:{left_color};">: {left_stat}</b></div>
                    <div class="metric-line"><span>Right Blind Spot</span> <b style="color:{right_color};">: {right_stat}</b></div>
                    <div class="metric-line"><span>Approaching Speed</span> <b>: {approaching_speed_kmh:.0f} km/h</b></div>
                    <div class="metric-line"><span>Lane Change Req</span> <b>: {lane_req}</b></div>
                    <div class="metric-line"><span>Lane Warning</span> <b>: {warning_str}</b></div>
                    <div class="metric-line"><span>Steering Assist</span> <b>: {steer_str}</b></div>
                </div>
                <div style="flex:0.8; text-align:center;">
                    <div class="mirror-container">
                        <div style="position:absolute; top:2px; left:4px; font-size:7px; color:#00E5FF; font-weight:bold;">SIDE MIRROR</div>
                        <div style="position:absolute; bottom:0; left:0; width:100%; height:32px; background:linear-gradient(to top, #142036, #09101E);">
                            <div style="width:20px; height:12px; background:#D32F2F; border-radius:2px; position:absolute; bottom:8px; right:20px; box-shadow:0 0 4px #FF1744;"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_accident_card(accident: Dict[str, Any], alert: Dict[str, Any]):
    """Renders Module 3: Accident Detection and Emergency Alert."""
    status_str = accident["status"]
    if status_str == "CONFIRMED_ACCIDENT":
        status_disp = '<span style="color:#FF1744; font-weight:700;">Confirmed Accident</span>'
        dot = '<span class="status-dot-red"></span>'
        sos_bg = "rgba(255, 23, 68, 0.25)"
        sos_border = "#FF1744"
        sos_text = "SENT"
        sos_status = '<span style="color:#FF1744; font-weight:700;">DISPATCHED</span>'
    elif status_str == "SUSPECTED_IMPACT":
        status_disp = '<span style="color:#FFD600; font-weight:700;">Suspected Impact</span>'
        dot = '<span class="status-dot-amber"></span>'
        sos_bg = "rgba(255, 214, 0, 0.2)"
        sos_border = "#FFD600"
        sos_text = "ARMED"
        sos_status = '<span style="color:#FFD600; font-weight:700;">ARMED</span>'
    else:
        status_disp = '<span style="color:#00E676; font-weight:700;">Normal</span>'
        dot = '<span class="status-dot-green"></span>'
        sos_bg = "rgba(0, 229, 255, 0.1)"
        sos_border = "#00E5FF"
        sos_text = "Ready"
        sos_status = '<span style="color:#00E676; font-weight:600;">Standby / Ready</span>'

    severity_str = accident["severity"] if accident["severity"] != "NONE" else "N/A"
    time_str = accident["timestamp"].split(" ")[1] if (accident["timestamp"] and " " in accident["timestamp"]) else "--:--:--"

    # Emergency Event History Item
    if accident["accident_confirmed"]:
        event_hist = f"<span style='color:#FF1744; font-weight:700;'>[LOGGED] {accident['severity']} ({accident['peak_decel_g']:.1f}g)</span>"
    else:
        event_hist = "<span style='color:#8A99AD;'>No Incidents Logged</span>"

    # Simulated Smartphone Emergency Contact SMS Data
    payload = alert.get("payload", {}) if isinstance(alert, dict) else {}
    sms_data = payload.get("simulated_sms") if isinstance(payload, dict) else None

    # Fallback to configured contact details
    recipient_name = "Sarah Connor (Family)"
    recipient_phone = "+1 (555) 019-2834"
    maps_url = f"https://www.google.com/maps?q={DEFAULT_LATITUDE},{DEFAULT_LONGITUDE}"
    
    if sms_data:
        recipient_name = sms_data.get("recipient_name", recipient_name)
        recipient_phone = sms_data.get("recipient_phone", recipient_phone)
        msg_body = sms_data.get("message_body", "")
        maps_url = sms_data.get("maps_url", maps_url)
    else:
        msg_body = (
            f"🚨 URGENT: Vehicle ADAS detected a SEVERE IMPACT at "
            f"{DEFAULT_LATITUDE:.4f}°N, {DEFAULT_LONGITUDE:.4f}°E. Airbags deployed. "
            f"Paramedics have been dispatched. View location: {maps_url}"
        )

    if accident["accident_confirmed"]:
        sms_bubble_html = f"""
        <div style="background:linear-gradient(135deg, #132746 0%, #0d1e37 100%); border:1px solid #00E5FF; border-left:3px solid #FF1744; border-radius:8px; padding:7px 9px; font-size:10px; line-height:1.45; color:#F0F4F8; box-shadow:0 0 10px rgba(255,23,68,0.3);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:3px;">
                <span style="color:#FF1744; font-weight:800; font-size:9.5px;">🚨 URGENT CRASH NOTIFICATION</span>
                <span style="color:#8A99AD; font-size:8.5px;">Just now</span>
            </div>
            <div style="margin-bottom:6px; font-size:9.5px; color:#E0E8F5;">
                {msg_body}
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <a href="{maps_url}" target="_blank" style="display:inline-flex; align-items:center; gap:4px; background:rgba(0,229,255,0.18); border:1px solid #00E5FF; color:#00E5FF; text-decoration:none; padding:2px 7px; border-radius:4px; font-size:9px; font-weight:700;">
                    📍 Open in Google Maps &rarr;
                </a>
                <span style="font-size:8.5px; color:#00E676; font-weight:600;">&#10003;&#10003; Delivered</span>
            </div>
        </div>
        """
    else:
        sms_bubble_html = """
        <div style="background:rgba(10,18,32,0.6); border:1px dashed #1B3254; border-radius:6px; padding:6px 8px; font-size:9.5px; color:#6F84A0; text-align:center;">
            <span>📡 Emergency Family SMS Service Armed</span><br/>
            <span style="font-size:8.5px; color:#4B6280;">Standby &bull; Awaiting crash event to trigger automated dispatch</span>
        </div>
        """

    st.markdown(
        f"""
        <div class="adas-panel">
            <div class="adas-panel-title">
                <span>&#9888; Accident Detection &amp; Emergency Alert</span>
                {dot}
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="flex:1.2; padding-right:8px;">
                    <div class="metric-line"><span>Status</span> <b>: {status_disp}</b></div>
                    <div class="metric-line"><span>Impact Severity</span> <b>: {severity_str}</b></div>
                    <div class="metric-line"><span>Timestamp</span> <b>: {time_str}</b></div>
                    <div class="metric-line"><span>Simulated GPS</span> <b>: {DEFAULT_LATITUDE}, {DEFAULT_LONGITUDE}</b></div>
                    <div class="metric-line"><span>SOS Status</span> <b>: {sos_status}</b></div>
                    <div class="metric-line"><span>Event History</span> <b>: {event_hist}</b></div>
                </div>
                <div style="flex:0.8; text-align:center;">
                    <div class="sos-circle" style="background:{sos_bg}; border-color:{sos_border};">
                        <div style="font-size:16px;">&#128222;</div>
                        <div style="font-size:10px; font-weight:800; letter-spacing:0.5px;">SOS</div>
                        <div style="font-size:8px; color:#8A99AD;">{sos_text}</div>
                    </div>
                </div>
            </div>
            <div style="margin-top:8px; padding-top:8px; border-top:1px solid #14243F;">
                <div style="background:#050A14; border:1px solid #1E3458; border-radius:10px; padding:8px 10px; box-shadow:0 4px 14px rgba(0,0,0,0.45);">
                    <div style="display:flex; justify-content:space-between; align-items:center; font-size:9px; color:#5D7595; margin-bottom:5px; border-bottom:1px solid #0E1D33; padding-bottom:3px;">
                        <span>📱 Family Smartphone (Simulated SMS)</span>
                        <span>5G &#128246; 100% &#128267;</span>
                    </div>
                    <div style="display:flex; align-items:center; gap:7px; margin-bottom:6px;">
                        <div style="width:24px; height:24px; border-radius:12px; background:rgba(0,229,255,0.15); border:1px solid #00E5FF; display:flex; align-items:center; justify-content:center; font-size:11px;">
                            👤
                        </div>
                        <div style="line-height:1.2;">
                            <div style="font-size:10px; font-weight:700; color:#FFFFFF;">{recipient_name}</div>
                            <div style="font-size:8.5px; color:#8A99AD;">{recipient_phone} &bull; Emergency SMS</div>
                        </div>
                    </div>
                    {sms_bubble_html}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_system_status_summary_card(snapshot: Dict[str, Any]):
    """Renders the System Status Summary card in the bottom panel."""
    aeb_ok = snapshot["active_aeb"]["warning_level"] != "COLLISION_OCCURRED"
    bsd_ok = not snapshot["blind_spot"]["unsafe_lane_change"]
    acc_ok = not snapshot["accident"]["accident_confirmed"]

    overall_safe = aeb_ok and bsd_ok and acc_ok

    if not acc_ok:
        status_pill = '<div style="background:#FF1744; color:#FFFFFF; border-radius:18px; padding:4px 14px; font-weight:800; font-size:12px; display:inline-block;">&#9888; CRASH DETECTED</div>'
    elif not bsd_ok or not aeb_ok:
        status_pill = '<div style="background:#FFD600; color:#000000; border-radius:18px; padding:4px 14px; font-weight:800; font-size:12px; display:inline-block;">&#9888; WARNING</div>'
    else:
        status_pill = '<div style="background:#00E676; color:#000000; border-radius:18px; padding:4px 14px; font-weight:800; font-size:12px; display:inline-block;">&#10004; SAFE</div>'

    st.markdown(
        f"""
        <div class="adas-panel" style="height:165px;">
            <div class="adas-panel-title">
                <span>&#10004; System Status Summary</span>
            </div>
            <div style="font-size:11px; line-height:1.7; color:#8A99AD;">
                <div style="display:flex; justify-content:space-between;">
                    <span>AEB Module</span> <b style="color:#00E676;">&#10004; OK</b>
                </div>
                <div style="display:flex; justify-content:space-between;">
                    <span>Blind-Spot System</span> <b style="color:#00E676;">&#10004; OK</b>
                </div>
                <div style="display:flex; justify-content:space-between;">
                    <span>Accident Detection</span> <b style="color:#00E676;">&#10004; OK</b>
                </div>
            </div>
            <div style="margin-top:10px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:11px; color:#8A99AD;">Overall Status</span>
                {status_pill}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
