"""
Autonomous Drive Lab — Unslopped 60 FPS Cockpit & Timeline Panel
Neutral graphite instrumentation UI displaying:
- Top playback & overlay toolbar (Start, Pause, Reset, Replay, Sensor rays, Overlays)
- 5-card cockpit (Sensor fusion, Simulated road view, Driving decision,
  Perception/planning/control, Mission status)
- Scenario timeline & end-of-run results panel with explicit "Unavailable" handling
  and transparent model limitations.
"""

import html
import json
from typing import Dict, Any
from config.settings import ROAD_FRICTION, DEFAULT_LATITUDE, DEFAULT_LONGITUDE
from simulation_3d.webgl_fallback_3d import build_threejs_scene_script


def generate_autonomous_lab_cockpit_html(
    scenario_result: Dict[str, Any],
    is_running: bool = True,
    auto_loop: bool = False,
    camera_mode: str = "chase",
    show_rays_init: bool = True,
    show_overlays_init: bool = True,
    contact_name: str = "Sarah Connor (Family)",
    contact_phone: str = "+1 (555) 019-2834",
) -> str:
    """
    Renders the Autonomous Drive Lab 3D cockpit and Scenario Timeline/Results panel
    driven deterministically by `scenario_result` from `core.scenarios.run_deterministic_scenario`.
    """
    frames = scenario_result["frames"]
    timeline = scenario_result["timeline"]
    summary = scenario_result["summary"]
    first_frame = frames[0]

    scenario_name = summary["scenario_name"]
    scenario_desc = summary["description"]
    road_cond = first_frame["road_condition"]
    mu = ROAD_FRICTION.get(road_cond, 0.85)
    road_label = f"{road_cond} (mu = {mu:.2f})"

    safe_contact_name = html.escape(contact_name or "Emergency Contact")
    safe_contact_phone = html.escape(contact_phone or "+1-800-555-0199")
    maps_url = f"https://www.google.com/maps?q={DEFAULT_LATITUDE},{DEFAULT_LONGITUDE}"

    summary_json = json.dumps(summary)
    limitations_html = " ".join(
        f"<li>{html.escape(lim)}</li>" for lim in summary.get("model_limitations", [])
    )

    scene_js = build_threejs_scene_script(
        ego_speed_kmh=first_frame["speed_kmh"],
        obstacle_distance=first_frame["obs_ground_truth"],
        road_condition=road_cond,
        aeb_warning=first_frame["warning_level"],
        left_hazard=first_frame["left_blocked"],
        right_hazard=first_frame["right_blocked"],
        braking_active=first_frame["braking_active"],
        camera_mode=camera_mode,
        is_running=is_running,
        auto_loop=auto_loop,
        canvas_height=344,
        frames_data=frames,
        timeline_data=timeline,
        show_rays_init=show_rays_init,
        show_overlays_init=show_overlays_init,
    )

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        html, body {{
            width: 100%;
            background: #0D0E11;
            color: #F1F3F6;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            font-variant-numeric: tabular-nums;
            user-select: none;
        }}
        .shell {{
            display: flex;
            flex-direction: column;
            gap: 12px;
            padding: 4px 2px 12px 2px;
        }}

        /* HEADER */
        .top-bar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding: 10px 16px;
            background: #14161B;
            border: 1px solid rgba(241, 243, 246, 0.08);
            border-radius: 12px;
            flex-wrap: wrap;
        }}
        .brand-wrap {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .brand-mark {{
            width: 32px; height: 32px;
            border-radius: 8px;
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.10);
            display: flex; align-items: center; justify-content: center;
            color: #22D3EE;
        }}
        .brand-title {{
            font-size: 16px;
            font-weight: 600;
            color: #F1F3F6;
            line-height: 1.2;
        }}
        .brand-sub {{
            font-size: 12px;
            color: #9CA3AF;
            margin-top: 2px;
        }}
        .toolbar {{
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .btn {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            height: 32px;
            padding: 0 12px;
            border-radius: 8px;
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.10);
            color: #E5E7EB;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }}
        .btn:hover {{
            background: #222630;
            border-color: rgba(241, 243, 246, 0.22);
        }}
        .btn-primary {{
            background: #F1F3F6;
            color: #0D0E11;
            border-color: #F1F3F6;
        }}
        .btn-primary:hover {{
            background: #E5E7EB;
            border-color: #E5E7EB;
        }}
        .btn-toggle.active {{
            border-color: rgba(34, 211, 238, 0.5);
            color: #22D3EE;
            background: rgba(34, 211, 238, 0.08);
        }}
        .divider-v {{
            width: 1px; height: 20px; background: rgba(241, 243, 246, 0.10);
        }}
        .status-badge {{
            display: inline-flex; align-items: center; gap: 6px;
            height: 32px; padding: 0 10px; border-radius: 8px;
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.08);
            font-size: 12px; font-weight: 500; color: #9CA3AF;
        }}
        .status-dot {{
            width: 7px; height: 7px; border-radius: 50%; background: #22C55E;
        }}

        /* CARDS */
        .card {{
            background: #14161B;
            border: 1px solid rgba(241, 243, 246, 0.08);
            border-radius: 12px;
            padding: 16px;
            display: flex;
            flex-direction: column;
        }}
        .card-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}
        .card-title {{
            font-size: 13px;
            font-weight: 600;
            color: #F1F3F6;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }}
        .card-meta {{
            font-size: 11.5px;
            color: #6B7280;
            font-weight: 500;
        }}

        /* MAIN 3-COLUMN GRID */
        .main-grid {{
            display: grid;
            grid-template-columns: 23% 50% 27%;
            gap: 12px;
            align-items: stretch;
        }}

        /* SENSOR FUSION */
        .sensor-list {{
            display: flex;
            flex-direction: column;
            gap: 8px;
        }}
        .sensor-row {{
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.06);
            border-radius: 8px;
            padding: 10px 12px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
        }}
        .sensor-left {{
            display: flex; align-items: center; gap: 8px;
        }}
        .sensor-name {{
            font-size: 12.5px; font-weight: 500; color: #F1F3F6;
        }}
        .sensor-desc {{
            font-size: 11px; color: #9CA3AF; margin-top: 2px;
        }}
        .sensor-state {{
            font-size: 11px; font-weight: 500; padding: 2px 8px; border-radius: 6px;
            background: rgba(34, 197, 94, 0.10); color: #22C55E;
            white-space: nowrap;
        }}
        .sensor-state.fault {{
            background: rgba(239, 68, 68, 0.14); color: #EF4444;
        }}
        .meter-block {{
            margin-top: 14px;
        }}
        .meter-top {{
            display: flex; justify-content: space-between; align-items: baseline;
            margin-bottom: 6px;
        }}
        .meter-label {{ font-size: 12px; color: #9CA3AF; font-weight: 500; }}
        .meter-val {{ font-size: 13px; color: #22D3EE; font-weight: 600; }}
        .meter-def {{ font-size: 11px; color: #6B7280; margin-top: 4px; }}
        .bar-track {{
            width: 100%; height: 6px; background: #222630; border-radius: 4px; overflow: hidden;
        }}
        .bar-fill {{
            height: 100%; background: #22D3EE; border-radius: 4px;
            transition: width 0.15s ease, background-color 0.15s ease;
        }}
        .kv-footer {{
            margin-top: auto;
            padding-top: 12px;
            border-top: 1px solid rgba(241, 243, 246, 0.08);
            display: flex; flex-direction: column; gap: 6px;
            font-size: 12px;
        }}
        .kv-row {{
            display: flex; justify-content: space-between; align-items: center; gap: 8px;
        }}
        .kv-k {{ color: #9CA3AF; }}
        .kv-v {{ color: #F1F3F6; font-weight: 500; text-align: right; }}

        /* 3D VIEWPORT */
        #canvas-container {{
            width: 100%;
            height: 344px;
            position: relative;
            border-radius: 8px;
            overflow: hidden;
            border: 1px solid rgba(241, 243, 246, 0.08);
            background: #0D0F13;
        }}
        .cam-btn {{
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.10);
            border-radius: 6px;
            color: #9CA3AF;
            padding: 3px 9px;
            font-size: 11.5px;
            font-weight: 500;
            cursor: pointer;
        }}
        .cam-btn.active {{
            background: #222630;
            border-color: rgba(34, 211, 238, 0.5);
            color: #F1F3F6;
        }}
        .vp-badge {{
            position: absolute; z-index: 10; pointer-events: none;
            background: rgba(17, 19, 24, 0.86);
            border: 1px solid rgba(241, 243, 246, 0.12);
            border-radius: 6px;
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 500;
            color: #E5E7EB;
        }}
        .vp-tl {{ top: 10px; left: 10px; }}
        .vp-stage {{
            top: 10px; right: 10px; max-width: 62%;
            border-color: rgba(34, 211, 238, 0.35);
            color: #F1F3F6;
        }}
        .vp-br {{ bottom: 10px; right: 10px; }}
        .vp-legend {{
            position: absolute; bottom: 10px; left: 10px; z-index: 10; pointer-events: none;
            background: rgba(17, 19, 24, 0.86);
            border: 1px solid rgba(241, 243, 246, 0.10);
            border-radius: 6px;
            padding: 4px 10px;
            display: flex; align-items: center; gap: 12px;
            font-size: 11px; color: #9CA3AF;
        }}
        .leg-item {{ display: inline-flex; align-items: center; gap: 6px; }}
        .leg-dash {{ width: 14px; border-top: 2px dashed #22D3EE; }}
        .leg-solid {{ width: 14px; border-top: 2px solid #E5E7EB; }}
        #fallback-card {{
            display: none; position: absolute; top: 50%; left: 50%;
            transform: translate(-50%, -50%); background: #14161B;
            border: 1px solid #EF4444; border-radius: 10px; padding: 16px;
            text-align: center; color: #F1F3F6; z-index: 50;
        }}

        /* DRIVING DECISION */
        .action-card {{
            background: #1A1D24;
            border: 1px solid rgba(34, 197, 94, 0.35);
            border-radius: 8px;
            padding: 10px 12px;
            margin-bottom: 10px;
        }}
        .action-head {{
            display: flex; align-items: center; gap: 8px;
            font-size: 14px; font-weight: 600; color: #F1F3F6;
        }}
        .action-reason {{
            font-size: 12px; color: #D1D5DB; margin-top: 4px; line-height: 1.35;
        }}
        .action-prohib {{
            font-size: 11.5px; color: #9CA3AF; margin-top: 4px; line-height: 1.35;
        }}
        .degraded-banner {{
            display: none;
            background: rgba(245, 158, 11, 0.12);
            border: 1px solid rgba(245, 158, 11, 0.38);
            border-radius: 8px;
            padding: 7px 10px;
            font-size: 11.5px;
            color: #FCD34D;
            margin-bottom: 10px;
        }}
        .telem-list {{
            display: flex; flex-direction: column; gap: 8px;
        }}
        .telem-item {{
            display: flex; flex-direction: column; gap: 4px;
        }}
        .telem-row {{
            display: flex; justify-content: space-between; align-items: baseline;
            font-size: 12px;
        }}
        .telem-lbl {{ color: #9CA3AF; }}
        .telem-def {{ font-size: 10.5px; color: #6B7280; }}
        .telem-val {{ font-weight: 600; color: #F1F3F6; }}

        /* BOTTOM PIPELINE + MISSION */
        .mid-bottom-grid {{
            display: grid;
            grid-template-columns: 58% 42%;
            gap: 12px;
        }}
        .pipe-row {{
            display: flex; align-items: center; gap: 8px;
        }}
        .pipe-box {{
            flex: 1;
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.08);
            border-radius: 8px;
            padding: 10px 12px;
        }}
        .pipe-box.active {{
            border-color: rgba(34, 211, 238, 0.50);
            background: #1E222B;
        }}
        .pipe-step-num {{ font-size: 11px; color: #22D3EE; font-weight: 600; margin-right: 4px; }}
        .pipe-step-lbl {{ font-size: 12.5px; color: #F1F3F6; font-weight: 600; }}
        .pipe-step-sub {{ font-size: 11.5px; color: #9CA3AF; margin-top: 3px; }}
        .pipe-arrow {{ color: #6B7280; font-size: 14px; }}
        .sms-box {{
            margin-top: 8px;
            padding: 8px 10px;
            border-radius: 8px;
            background: rgba(239, 68, 68, 0.12);
            border: 1px solid rgba(239, 68, 68, 0.40);
            font-size: 11.5px;
            color: #FEE2E2;
            display: none;
            justify-content: space-between;
            align-items: center;
        }}
        .sms-box a {{ color: #22D3EE; text-decoration: none; font-weight: 500; }}

        /* TIMELINE & END-OF-RUN RESULTS PANEL */
        .results-grid {{
            display: grid;
            grid-template-columns: 56% 44%;
            gap: 12px;
        }}
        .timeline-list {{
            display: flex;
            flex-direction: column;
            gap: 6px;
            max-height: 170px;
            overflow-y: auto;
        }}
        .tl-item {{
            display: grid;
            grid-template-columns: 56px 130px 1fr;
            gap: 8px;
            align-items: baseline;
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.06);
            border-radius: 8px;
            padding: 7px 10px;
            font-size: 12px;
        }}
        .tl-time {{ color: #22D3EE; font-weight: 600; }}
        .tl-type {{ font-weight: 500; color: #F1F3F6; }}
        .tl-detail {{ color: #9CA3AF; }}
        .summary-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
        }}
        .stat-box {{
            background: #1A1D24;
            border: 1px solid rgba(241, 243, 246, 0.06);
            border-radius: 8px;
            padding: 10px 12px;
        }}
        .stat-lbl {{ font-size: 11px; color: #9CA3AF; }}
        .stat-val {{ font-size: 15px; font-weight: 600; color: #F1F3F6; margin-top: 3px; }}
        .limitations-box {{
            margin-top: 10px;
            padding-top: 10px;
            border-top: 1px solid rgba(241, 243, 246, 0.08);
            font-size: 11.5px;
            color: #6B7280;
        }}
        .limitations-box ul {{
            margin-left: 16px;
            margin-top: 4px;
            display: flex;
            flex-direction: column;
            gap: 2px;
        }}
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
    <div class="shell">
        <!-- HEADER BAR -->
        <div class="top-bar">
            <div class="brand-wrap">
                <div class="brand-mark">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 3L21 19H3L12 3Z"/>
                        <path d="M12 10v4"/>
                    </svg>
                </div>
                <div>
                    <div class="brand-title">Autonomous Drive Lab</div>
                    <div class="brand-sub">Scenario: {html.escape(scenario_name)} &mdash; {html.escape(scenario_desc)}</div>
                </div>
            </div>

            <div class="toolbar">
                <button class="btn btn-primary" onclick="window.simControl('play')" title="Start simulation">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><polygon points="6 4 20 12 6 20 6 4"/></svg>
                    Start
                </button>
                <button class="btn" onclick="window.simControl('pause')" title="Pause simulation">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>
                    Pause
                </button>
                <button class="btn" onclick="window.simControl('reset')" title="Reset simulation">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>
                    Reset
                </button>
                <button class="btn" onclick="window.simControl('replay')" title="Replay from start">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><polygon points="5 4 15 12 5 20 5 4"/><line x1="19" y1="5" x2="19" y2="19"/></svg>
                    Replay
                </button>

                <div class="divider-v"></div>

                <button id="btn-toggle-rays" class="btn btn-toggle {'active' if show_rays_init else ''}" onclick="toggleRays()">
                    Sensor rays
                </button>
                <button id="btn-toggle-overlays" class="btn btn-toggle {'active' if show_overlays_init else ''}" onclick="toggleOverlays()">
                    Detection overlays
                </button>

                <div class="status-badge">
                    <span id="hdr-dot" class="status-dot" style="background:#22D3EE;"></span>
                    <span id="hdr-state">Ready</span>
                </div>
            </div>
        </div>

        <!-- MAIN 3-COLUMN COCKPIT -->
        <div class="main-grid">
            <!-- LEFT: SENSOR FUSION -->
            <div class="card">
                <div class="card-head">
                    <div class="card-title">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="1.5"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a8 8 0 0 0 0-6"/><path d="M4.6 9a8 8 0 0 0 0 6"/></svg>
                        Sensor fusion
                    </div>
                    <span class="card-meta">Live inputs</span>
                </div>

                <div class="sensor-list">
                    <div class="sensor-row">
                        <div>
                            <div class="sensor-name">Camera</div>
                            <div class="sensor-desc" id="cam-desc">Lane and object perception</div>
                        </div>
                        <span class="sensor-state" id="cam-state">Nominal</span>
                    </div>
                    <div class="sensor-row">
                        <div>
                            <div class="sensor-name">Radar</div>
                            <div class="sensor-desc" id="rad-desc">Range and closing speed</div>
                        </div>
                        <span class="sensor-state" id="rad-state">Nominal</span>
                    </div>
                    <div class="sensor-row">
                        <div>
                            <div class="sensor-name">GPS / IMU</div>
                            <div class="sensor-desc" id="imu-desc">Pose and deceleration shock</div>
                        </div>
                        <span class="sensor-state" id="imu-state">Nominal</span>
                    </div>
                </div>

                <div class="meter-block">
                    <div class="meter-top">
                        <span class="meter-label">Sensor agreement</span>
                        <span class="meter-val" id="val-agreement">93%</span>
                    </div>
                    <div class="bar-track">
                        <div class="bar-fill" id="bar-agreement" style="width:93%;"></div>
                    </div>
                    <div class="meter-def">Cross-check consistency between camera and radar target state</div>
                </div>

                <div class="kv-footer">
                    <div class="kv-row">
                        <span class="kv-k">Road surface</span>
                        <span class="kv-v">{road_label}</span>
                    </div>
                    <div class="kv-row">
                        <span class="kv-k">Left blind-spot zone</span>
                        <span class="kv-v" id="bsd-left-zone">Clear</span>
                    </div>
                    <div class="kv-row">
                        <span class="kv-k">Right blind-spot zone</span>
                        <span class="kv-v" id="bsd-right-zone">Clear</span>
                    </div>
                </div>
            </div>

            <!-- CENTER: SIMULATED ROAD VIEW -->
            <div class="card" style="padding:12px 14px;">
                <div class="card-head" style="margin-bottom:8px;">
                    <div class="card-title">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="1.5"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M9 14l2-4 2 4"/></svg>
                        Simulated road view
                    </div>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span class="card-meta">Cam 01 — Front</span>
                        <div style="display:flex; gap:4px;">
                            <button id="btn-chase" class="cam-btn active" onclick="setCameraMode('chase')">Chase</button>
                            <button id="btn-top" class="cam-btn" onclick="setCameraMode('top')">Top</button>
                            <button id="btn-hood" class="cam-btn" onclick="setCameraMode('hood')">Hood</button>
                        </div>
                    </div>
                </div>

                <div id="canvas-container">
                    <div id="vp-lane-pill" class="vp-badge vp-tl">Lane tracking: Active</div>
                    <div id="vp-stage-pill" class="vp-badge vp-stage">Ready &mdash; click Start to run 15.0 s scenario</div>
                    <div class="vp-legend">
                        <span class="leg-item"><span class="leg-dash"></span>Planned path</span>
                        <span class="leg-item"><span class="leg-solid"></span>Current path</span>
                    </div>
                    <div id="vp-pilot-pill" class="vp-badge vp-br">Autopilot active</div>
                    <div id="fallback-card">
                        <div style="font-size:14px; font-weight:600; color:#EF4444; margin-bottom:6px;">3D WebGL unavailable</div>
                        <div style="font-size:12px; color:#9CA3AF;">Enable hardware WebGL acceleration in your browser.</div>
                    </div>
                </div>
            </div>

            <!-- RIGHT: DRIVING DECISION -->
            <div class="card">
                <div class="card-head">
                    <div class="card-title">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="1.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                        Driving decision
                    </div>
                    <span class="card-meta">Explainable state</span>
                </div>

                <div id="degraded-banner" class="degraded-banner">
                    Degraded sensing active
                </div>

                <div id="action-card" class="action-card">
                    <div class="action-head">
                        <span id="action-dot" class="status-dot"></span>
                        <span id="action-title">Follow lane</span>
                    </div>
                    <div class="action-reason" id="action-hazard">Trigger: No active hazard detected</div>
                    <div class="action-prohib" id="action-prohibited">Prohibited lane changes: None</div>
                </div>

                <div class="telem-list">
                    <div class="telem-item">
                        <div class="telem-row">
                            <span class="telem-lbl">Speed (km/h)</span>
                            <span class="telem-val" id="val-speed">0.0 km/h</span>
                        </div>
                        <div class="bar-track"><div id="bar-speed" class="bar-fill" style="width:0%;"></div></div>
                    </div>

                    <div class="telem-item">
                        <div class="telem-row">
                            <span class="telem-lbl">Steering input (deg) <span class="telem-def">+right / -left</span></span>
                            <span class="telem-val" id="val-steer">0.0 deg</span>
                        </div>
                        <div class="bar-track"><div id="bar-steer" class="bar-fill" style="width:50%; background:#60A5FA;"></div></div>
                    </div>

                    <div class="telem-item">
                        <div class="telem-row">
                            <span class="telem-lbl">Brake input (%) <span class="telem-def">of max road grip</span></span>
                            <span class="telem-val" id="val-brake">0%</span>
                        </div>
                        <div class="bar-track"><div id="bar-brake" class="bar-fill" style="width:0%; background:#F59E0B;"></div></div>
                    </div>
                </div>

                <div class="kv-footer" style="margin-top:10px;">
                    <div class="kv-row">
                        <span class="kv-k">Time to collision (gap / closing)</span>
                        <span class="kv-v" id="val-ttc">Unavailable</span>
                    </div>
                    <div class="kv-row">
                        <span class="kv-k">Stopping distance (react + brake)</span>
                        <span class="kv-v" id="val-stop">Unavailable</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- MIDDLE-BOTTOM: PIPELINE + MISSION STATUS -->
        <div class="mid-bottom-grid">
            <div class="card">
                <div class="card-head" style="margin-bottom:8px;">
                    <div class="card-title">Perception, planning, and control</div>
                    <span class="card-meta">Active loop stage</span>
                </div>
                <div class="pipe-row">
                    <div id="pipe-1" class="pipe-box">
                        <div><span class="pipe-step-num">01</span><span class="pipe-step-lbl">Perception</span></div>
                        <div class="pipe-step-sub">Camera, radar, blind-spot zones</div>
                    </div>
                    <span class="pipe-arrow">&rarr;</span>
                    <div id="pipe-2" class="pipe-box active">
                        <div><span class="pipe-step-num">02</span><span class="pipe-step-lbl">Planning</span></div>
                        <div class="pipe-step-sub">Path hold, lane block, AEB horizon</div>
                    </div>
                    <span class="pipe-arrow">&rarr;</span>
                    <div id="pipe-3" class="pipe-box">
                        <div><span class="pipe-step-num">03</span><span class="pipe-step-lbl">Control</span></div>
                        <div class="pipe-step-sub">Steering nudge, braking, eCall alert</div>
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="card-head" style="margin-bottom:8px;">
                    <div class="card-title">Mission status</div>
                    <span class="card-meta" id="val-sim-time">00.0 / 12.0 s</span>
                </div>
                <div class="bar-track" style="margin-bottom:10px;">
                    <div id="mission-bar" class="bar-fill" style="width:0%;"></div>
                </div>
                <div class="kv-row" style="font-size:12px;">
                    <span class="kv-k">Collision monitoring</span>
                    <span class="kv-v" id="val-coll-mon" style="color:#22C55E;">Enabled (Simulated)</span>
                </div>
                <div class="kv-row" style="font-size:12px; margin-top:4px;" id="sos-standby">
                    <span class="kv-k">Emergency alert channel</span>
                    <span class="kv-v">Armed ({safe_contact_name})</span>
                </div>
                <div id="sms-box" class="sms-box">
                    <span>Simulated SOS dispatched to {safe_contact_name} ({safe_contact_phone})</span>
                    <a href="{maps_url}" target="_blank">View map</a>
                </div>
            </div>
        </div>

        <!-- SCENARIO TIMELINE & END-OF-RUN RESULTS -->
        <div class="card">
            <div class="card-head">
                <div class="card-title">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    Scenario timeline and results
                </div>
                <span class="card-meta" id="run-status-label">Run in progress</span>
            </div>

            <div class="results-grid">
                <div>
                    <div class="card-meta" style="margin-bottom:6px;">Recorded safety events</div>
                    <div id="timeline-list" class="timeline-list">
                        <div class="tl-item"><span class="tl-time">00.0 s</span><span class="tl-type">Initialized</span><span class="tl-detail">Monitoring nominal lane and blind-spot zones</span></div>
                    </div>
                </div>

                <div>
                    <div class="card-meta" style="margin-bottom:6px;">End-of-run summary</div>
                    <div class="summary-grid">
                        <div class="stat-box">
                            <div class="stat-lbl">Minimum clearance</div>
                            <div class="stat-val" id="res-clearance">Pending</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-lbl">Collision status</div>
                            <div class="stat-val" id="res-collision">Pending</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-lbl">Detection-to-intervention</div>
                            <div class="stat-val" id="res-det-int">Pending</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-lbl">Lane change blocked</div>
                            <div class="stat-val" id="res-lane-blocked">Pending</div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="limitations-box">
                <strong>Simulation scope and model limitations</strong>
                <ul>{limitations_html}</ul>
            </div>
        </div>
    </div>

    <script>
        const runSummary = {summary_json};
        let raysOn = {"true" if show_rays_init else "false"};
        let overlaysOn = {"true" if show_overlays_init else "false"};

        function toggleRays() {{
            raysOn = !raysOn;
            document.getElementById('btn-toggle-rays').classList.toggle('active', raysOn);
            if (typeof window.setOverlaysVisible === 'function') {{
                window.setOverlaysVisible(raysOn, overlaysOn);
            }}
        }}

        function toggleOverlays() {{
            overlaysOn = !overlaysOn;
            document.getElementById('btn-toggle-overlays').classList.toggle('active', overlaysOn);
            if (typeof window.setOverlaysVisible === 'function') {{
                window.setOverlaysVisible(raysOn, overlaysOn);
            }}
        }}

        window.onPlayStateChange = function(running, playTime) {{
            const st = document.getElementById('hdr-state');
            const dot = document.getElementById('hdr-dot');
            if (running) {{
                st.textContent = 'Running';
                dot.style.background = '#22C55E';
            }} else if (playTime >= runSummary.duration_s - 0.05) {{
                st.textContent = 'Completed';
                dot.style.background = '#22D3EE';
            }} else if (playTime <= 0.01) {{
                st.textContent = 'Ready';
                dot.style.background = '#22D3EE';
            }} else {{
                st.textContent = 'Paused';
                dot.style.background = '#F59E0B';
            }}
        }};

        window.onAdasTick = function(fr, events, running, totalDur) {{
            window.onPlayStateChange(running, fr.t);

            const stagePill = document.getElementById('vp-stage-pill');
            if (!running && fr.t <= 0.01) {{
                stagePill.textContent = 'Ready — click Start above to watch 15.0 s scenario';
                stagePill.style.borderColor = 'rgba(34, 211, 238, 0.45)';
            }} else {{
                stagePill.textContent = fr.stage_banner || 'Simulating scenario';
                stagePill.style.borderColor = fr.severity === 'danger'
                    ? 'rgba(239, 68, 68, 0.5)'
                    : (fr.severity === 'warning' ? 'rgba(245, 158, 11, 0.5)' : 'rgba(34, 211, 238, 0.35)');
            }}

            // 1. Sensor health & agreement
            const camEl = document.getElementById('cam-state');
            const camDesc = document.getElementById('cam-desc');
            camEl.textContent = fr.camera_ok ? 'Nominal' : 'Offline';
            camEl.className = fr.camera_ok ? 'sensor-state' : 'sensor-state fault';
            camDesc.textContent = fr.camera_ok ? 'Lane and object perception' : 'Degraded: lane boundaries unavailable';

            const radEl = document.getElementById('rad-state');
            const radDesc = document.getElementById('rad-desc');
            radEl.textContent = fr.radar_ok ? 'Nominal' : 'Offline';
            radEl.className = fr.radar_ok ? 'sensor-state' : 'sensor-state fault';
            radDesc.textContent = fr.radar_ok ? 'Range and closing speed' : 'Degraded: range and TTC unavailable';

            const imuEl = document.getElementById('imu-state');
            const imuDesc = document.getElementById('imu-desc');
            imuEl.textContent = fr.crash_confirmed ? 'Shock' : 'Nominal';
            imuEl.className = fr.crash_confirmed ? 'sensor-state fault' : 'sensor-state';
            imuDesc.textContent = fr.crash_confirmed ? 'Impact >= 3.8 g confirmed' : 'Pose and deceleration shock';

            document.getElementById('val-agreement').textContent = fr.sensor_agreement_pct + '%';
            const agBar = document.getElementById('bar-agreement');
            agBar.style.width = fr.sensor_agreement_pct + '%';
            agBar.style.background = fr.sensor_agreement_pct < 65 ? '#F59E0B' : '#22D3EE';

            const lBsd = document.getElementById('bsd-left-zone');
            lBsd.textContent = fr.left_blocked ? 'Occupied' : 'Clear';
            lBsd.style.color = fr.left_blocked ? '#F59E0B' : '#22C55E';

            const rBsd = document.getElementById('bsd-right-zone');
            rBsd.textContent = fr.right_blocked ? 'Occupied' : 'Clear';
            rBsd.style.color = fr.right_blocked ? '#F59E0B' : '#22C55E';

            // 2. Degraded sensing banner
            const degBanner = document.getElementById('degraded-banner');
            if (fr.degraded_sensing) {{
                degBanner.style.display = 'block';
                if (!fr.radar_ok) {{
                    degBanner.textContent = 'Degraded sensing: Radar offline — TTC and stopping distance unavailable';
                }} else if (!fr.camera_ok) {{
                    degBanner.textContent = 'Degraded sensing: Camera offline — lane tracking degraded';
                }} else {{
                    degBanner.textContent = 'Degraded sensing: Camera-radar disagreement near roadside barrier';
                }}
            }} else {{
                degBanner.style.display = 'none';
            }}

            // 3. Driving decision explanation
            const aCard = document.getElementById('action-card');
            const aDot = document.getElementById('action-dot');
            document.getElementById('action-title').textContent = fr.action;
            document.getElementById('action-hazard').textContent = 'Trigger: ' + fr.trigger_hazard;
            document.getElementById('action-prohibited').textContent = 'Prohibited lane changes: ' + fr.prohibited_text;

            if (fr.severity === 'danger') {{
                aCard.style.borderColor = 'rgba(239, 68, 68, 0.50)';
                aDot.style.background = '#EF4444';
            }} else if (fr.severity === 'warning') {{
                aCard.style.borderColor = 'rgba(245, 158, 11, 0.50)';
                aDot.style.background = '#F59E0B';
            }} else {{
                aCard.style.borderColor = 'rgba(34, 197, 94, 0.35)';
                aDot.style.background = '#22C55E';
            }}

            // 4. Viewport badges
            const vpLane = document.getElementById('vp-lane-pill');
            if (!fr.camera_ok) {{
                vpLane.textContent = 'Lane tracking: Degraded (Camera offline)';
                vpLane.style.color = '#F59E0B';
            }} else if (fr.unsafe_lane_change) {{
                vpLane.textContent = fr.both_occupied ? 'Lane hold: Both blind spots occupied' : 'Steering nudge: Lane change blocked';
                vpLane.style.color = '#F59E0B';
            }} else {{
                vpLane.textContent = 'Lane tracking: Active';
                vpLane.style.color = '#22C55E';
            }}

            const vpPilot = document.getElementById('vp-pilot-pill');
            if (fr.crash_confirmed) {{
                vpPilot.textContent = 'Emergency SOS dispatched';
                vpPilot.style.color = '#EF4444';
            }} else if (!fr.radar_ok) {{
                vpPilot.textContent = 'Degraded caution mode';
                vpPilot.style.color = '#F59E0B';
            }} else if (fr.braking_active) {{
                vpPilot.textContent = 'AEB active';
                vpPilot.style.color = '#EF4444';
            }} else {{
                vpPilot.textContent = 'Autopilot active';
                vpPilot.style.color = '#22C55E';
            }}

            // 5. Telemetry bars & metrics (mark unavailable explicitly)
            document.getElementById('val-speed').textContent = fr.speed_kmh.toFixed(1) + ' km/h';
            document.getElementById('bar-speed').style.width = Math.min(100, (fr.speed_kmh / 120) * 100) + '%';

            const steerSign = fr.steer_deg > 0 ? '+' : '';
            document.getElementById('val-steer').textContent = steerSign + fr.steer_deg.toFixed(1) + ' deg';
            document.getElementById('bar-steer').style.width = Math.min(100, Math.max(8, 50 + fr.steer_deg * 3)) + '%';

            document.getElementById('val-brake').textContent = fr.brake_pct + '%';
            const bBar = document.getElementById('bar-brake');
            bBar.style.width = fr.brake_pct + '%';
            bBar.style.background = fr.brake_pct >= 75 ? '#EF4444' : '#F59E0B';

            const ttcEl = document.getElementById('val-ttc');
            if (fr.ttc === null || fr.ttc === undefined) {{
                ttcEl.textContent = 'Unavailable';
                ttcEl.style.color = '#F59E0B';
            }} else if (fr.ttc > 100) {{
                ttcEl.textContent = 'Non-closing (>100 s)';
                ttcEl.style.color = '#9CA3AF';
            }} else {{
                ttcEl.textContent = fr.ttc.toFixed(2) + ' s';
                ttcEl.style.color = fr.ttc < 2.0 ? '#EF4444' : '#F1F3F6';
            }}

            const stopEl = document.getElementById('val-stop');
            if (fr.stop_dist === null || fr.stop_dist === undefined) {{
                stopEl.textContent = 'Unavailable';
                stopEl.style.color = '#F59E0B';
            }} else {{
                stopEl.textContent = fr.stop_dist.toFixed(1) + ' m';
                stopEl.style.color = '#F1F3F6';
            }}

            // 6. Pipeline highlight & Mission Status
            const p1 = document.getElementById('pipe-1');
            const p2 = document.getElementById('pipe-2');
            const p3 = document.getElementById('pipe-3');
            p1.classList.toggle('active', fr.degraded_sensing || fr.false_barrier_echo);
            p2.classList.toggle('active', !fr.braking_active && !fr.unsafe_lane_change && !fr.crash_confirmed);
            p3.classList.toggle('active', fr.braking_active || fr.unsafe_lane_change || fr.crash_confirmed);

            document.getElementById('val-sim-time').textContent = fr.t.toFixed(1).padStart(4, '0') + ' / ' + totalDur.toFixed(1) + ' s';
            document.getElementById('mission-bar').style.width = Math.min(100, (fr.t / Math.max(0.1, totalDur)) * 100).toFixed(0) + '%';

            if (fr.crash_confirmed) {{
                document.getElementById('sms-box').style.display = 'flex';
                document.getElementById('sos-standby').style.display = 'none';
            }} else {{
                document.getElementById('sms-box').style.display = 'none';
                document.getElementById('sos-standby').style.display = 'flex';
            }}

            // 7. Scenario Timeline & End-of-Run Results
            const tlContainer = document.getElementById('timeline-list');
            const visibleEvents = (events || []).filter(e => e.time_s <= fr.t + 0.01);
            if (visibleEvents.length === 0) {{
                tlContainer.innerHTML = '<div class="tl-item"><span class="tl-time">00.0 s</span><span class="tl-type">Nominal</span><span class="tl-detail">No hazard or intervention recorded so far</span></div>';
            }} else {{
                tlContainer.innerHTML = visibleEvents.map(e => {{
                    const clr = e.event_type === 'HAZARD_CLEARED' ? '#22C55E' : (e.event_type === 'INTERVENTION' ? '#22D3EE' : '#F59E0B');
                    return '<div class="tl-item">' +
                        '<span class="tl-time">' + e.time_s.toFixed(2) + ' s</span>' +
                        '<span class="tl-type" style="color:' + clr + ';">' + e.title + '</span>' +
                        '<span class="tl-detail">' + e.detail + '</span>' +
                    '</div>';
                }}).join('');
            }}

            const runDone = fr.t >= totalDur - 0.06;
            const statusLbl = document.getElementById('run-status-label');
            if (runDone) {{
                statusLbl.textContent = 'Run complete';
                statusLbl.style.color = '#22D3EE';
                document.getElementById('res-clearance').textContent =
                    typeof runSummary.minimum_clearance_m === 'number'
                        ? runSummary.minimum_clearance_m.toFixed(2) + ' m'
                        : runSummary.minimum_clearance_m;
                document.getElementById('res-collision').textContent = runSummary.collision_status;
                document.getElementById('res-det-int').textContent =
                    typeof runSummary.detection_to_intervention_s === 'number'
                        ? runSummary.detection_to_intervention_s.toFixed(2) + ' s'
                        : runSummary.detection_to_intervention_s;
                document.getElementById('res-lane-blocked').textContent = runSummary.lane_change_blocked;
            }} else {{
                statusLbl.textContent = 'Run in progress (' + fr.t.toFixed(1) + ' / ' + totalDur.toFixed(1) + ' s)';
                statusLbl.style.color = '#9CA3AF';
                document.getElementById('res-clearance').textContent = 'Pending completion';
                document.getElementById('res-collision').textContent = 'Pending completion';
                document.getElementById('res-det-int').textContent = 'Pending completion';
                document.getElementById('res-lane-blocked').textContent = 'Pending completion';
            }}
        }};

        {scene_js}
    </script>
</body>
</html>
"""
