"""
Performance Analysis Charts & Benchmark Tables
Generates the 5 bottom telemetry charts and strategy comparison table using actual simulation history:
1. Vehicle Speed vs Time
2. Obstacle Distance vs Time
3. TTC vs Time (with critical collision threshold line)
4. Braking Distance Comparison (Conventional vs Fixed AEB vs Proposed Adaptive AEB)
5. Blind-Spot & Safety Events Timeline
"""

from typing import List, Dict, Any
import plotly.graph_objects as go
import pandas as pd
from config.settings import COLORS, ROAD_FRICTION, GRAVITY


def create_bottom_panel_charts(
    history: List[Dict[str, Any]],
    current_speed_kmh: float,
    current_obstacle_dist: float,
    current_ttc: float,
    road_condition: str,
    sensor_delay: float = 0.08,
    actuator_delay: float = 0.15
):
    """
    Creates the 5 compact performance charts displayed in the bottom row.
    Directly binds to actual simulation history data.
    """
    # Fallback to single point if history is empty
    if not history:
        times = [0.0]
        speeds = [current_speed_kmh]
        distances = [current_obstacle_dist]
        ttcs = [min(5.0, max(0.0, current_ttc))]
        left_hazards = [0]
        right_hazards = [0]
        interventions = [0]
    else:
        times = [s["time"] for s in history]
        speeds = [s["ego_state"]["speed_kmh"] for s in history]
        distances = [s["obstacle"]["distance"] for s in history]
        ttcs = [min(5.0, max(0.0, s["active_aeb"]["ttc"])) for s in history]
        left_hazards = [1 if (s["blind_spot"]["left_vehicle_present"] or s["blind_spot"]["left_rear_approaching"]) else 0 for s in history]
        right_hazards = [1 if (s["blind_spot"]["right_vehicle_present"] or s["blind_spot"]["right_rear_approaching"]) else 0 for s in history]
        interventions = [1 if s["blind_spot"]["steering_intervention_active"] else 0 for s in history]

    # Common layout styles - Compact, Responsive & High-Contrast
    common_layout = dict(
        template="plotly_dark",
        paper_bgcolor=COLORS["card_dark"],
        plot_bgcolor=COLORS["card_dark"],
        margin=dict(l=32, r=12, t=28, b=24),
        height=165,
        font=dict(size=9, color="#8A99AD"),
        xaxis=dict(
            showgrid=True,
            gridcolor="#13233E",
            zeroline=False,
            title=dict(text="Time (s)", font=dict(size=8.5, color="#8A99AD"))
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#13233E",
            zeroline=False
        )
    )

    # -------------------------------------------------------------
    # Chart 1: Vehicle Speed vs Time
    # -------------------------------------------------------------
    fig_speed = go.Figure()
    fig_speed.add_trace(go.Scatter(
        x=times, y=speeds,
        mode="lines",
        name="Speed",
        line=dict(color="#00E5FF", width=2.5),
        fill="tozeroy",
        fillcolor="rgba(0, 229, 255, 0.08)"
    ))
    l_spd = common_layout.copy()
    l_spd.update(
        title=dict(text="Vehicle Speed vs Time", font=dict(size=11, color="#FFFFFF")),
        yaxis=dict(title=dict(text="Speed (km/h)", font=dict(size=8.5)), range=[0, max(120, max(speeds) * 1.15)], showgrid=True, gridcolor="#13233E")
    )
    fig_speed.update_layout(l_spd)

    # -------------------------------------------------------------
    # Chart 2: Distance to Obstacle vs Time
    # -------------------------------------------------------------
    fig_dist = go.Figure()
    fig_dist.add_trace(go.Scatter(
        x=times, y=distances,
        mode="lines",
        name="Distance",
        line=dict(color="#FFA000", width=2.5),
        fill="tozeroy",
        fillcolor="rgba(255, 160, 0, 0.08)"
    ))
    l_dst = common_layout.copy()
    l_dst.update(
        title=dict(text="Distance to Obstacle", font=dict(size=11, color="#FFFFFF")),
        yaxis=dict(title=dict(text="Distance (m)", font=dict(size=8.5)), range=[0, max(75, max(distances) * 1.15)], showgrid=True, gridcolor="#13233E")
    )
    fig_dist.update_layout(l_dst)

    # -------------------------------------------------------------
    # Chart 3: TTC vs Time (with critical 1.8s threshold)
    # -------------------------------------------------------------
    fig_ttc = go.Figure()
    fig_ttc.add_trace(go.Scatter(
        x=times, y=ttcs,
        mode="lines",
        name="TTC",
        line=dict(color="#00E676", width=2.5)
    ))
    # Red critical threshold line at 1.8s
    fig_ttc.add_hline(
        y=1.8,
        line_dash="dash",
        line_color="#FF1744",
        line_width=1.5,
        annotation_text="Critical (1.8s)",
        annotation_position="bottom right",
        annotation_font=dict(size=8, color="#FF1744")
    )
    l_ttc = common_layout.copy()
    l_ttc.update(
        title=dict(text="TTC vs Time", font=dict(size=11, color="#FFFFFF")),
        yaxis=dict(title=dict(text="TTC (s)", font=dict(size=8.5)), range=[0, 4.5], showgrid=True, gridcolor="#13233E")
    )
    fig_ttc.update_layout(l_ttc)

    # -------------------------------------------------------------
    # Chart 4: Braking Distance Comparison (Bar Chart)
    # -------------------------------------------------------------
    v0 = current_speed_kmh / 3.6
    mu = ROAD_FRICTION.get(road_condition, 0.85)
    sys_delay = sensor_delay + actuator_delay

    # 1. Conventional Driver (1.3s human delay + 5.0 m/s^2 braking clamped by mu)
    d_conv = (v0 * (1.3 + sys_delay)) + ((v0 ** 2) / (2.0 * min(5.0, mu * GRAVITY)))
    # 2. Fixed AEB (0.23s delay + 6.0 m/s^2 clamped by mu)
    d_fixed = (v0 * sys_delay) + ((v0 ** 2) / (2.0 * min(6.0, mu * GRAVITY)))
    # 3. Proposed Adaptive AEB (100% available friction utilized safely)
    d_adapt = (v0 * sys_delay) + ((v0 ** 2) / (2.0 * (mu * GRAVITY)))

    bar_x = ["Conventional", "Fixed AEB", "Adaptive AEB"]
    bar_y = [round(d_conv, 1), round(d_fixed, 1), round(d_adapt, 1)]
    bar_colors = ["#007BFF", "#FFA000", "#00E676"]

    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        x=bar_x,
        y=bar_y,
        marker=dict(color=bar_colors, line=dict(width=0)),
        text=[f"{val:.0f} m" for val in bar_y],
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=9.5, family="Inter")
    ))

    l_bar = common_layout.copy()
    l_bar.update(
        title=dict(text="Braking Distance Comparison", font=dict(size=11, color="#FFFFFF")),
        yaxis=dict(title=dict(text="Stop Dist (m)", font=dict(size=8.5)), range=[0, max(100, max(bar_y) * 1.3)], showgrid=True, gridcolor="#13233E"),
        xaxis=dict(showgrid=False)
    )
    fig_bar.update_layout(l_bar)

    # -------------------------------------------------------------
    # Chart 5: Blind-Spot Detection & Intervention Events Timeline
    # -------------------------------------------------------------
    fig_events = go.Figure()
    fig_events.add_trace(go.Scatter(
        x=times, y=left_hazards,
        mode="lines",
        name="Left Hazard",
        line=dict(color="#FFD600", width=2)
    ))
    fig_events.add_trace(go.Scatter(
        x=times, y=right_hazards,
        mode="lines",
        name="Right Hazard",
        line=dict(color="#FF9100", width=2)
    ))
    fig_events.add_trace(go.Scatter(
        x=times, y=interventions,
        mode="lines",
        name="Steering Intervention",
        line=dict(color="#FF1744", width=2.5, dash="dot")
    ))
    l_evt = common_layout.copy()
    l_evt.update(
        title=dict(text="Blind-Spot & Intervention Events", font=dict(size=11, color="#FFFFFF")),
        yaxis=dict(title=dict(text="Trigger", font=dict(size=8.5)), range=[-0.1, 1.25], tickvals=[0, 1], ticktext=["OFF", "ACTIVE"], showgrid=True, gridcolor="#13233E"),
        showlegend=False
    )
    fig_events.update_layout(l_evt)

    return fig_speed, fig_dist, fig_ttc, fig_bar, fig_events


def calculate_strategy_comparison_table(
    speed_kmh: float,
    initial_obstacle_dist: float,
    road_condition: str,
    sensor_delay: float = 0.08,
    actuator_delay: float = 0.15
) -> pd.DataFrame:
    """Computes exact comparative benchmark across braking strategies."""
    v0 = speed_kmh / 3.6
    mu = ROAD_FRICTION.get(road_condition, 0.85)
    max_road_decel = mu * GRAVITY
    sys_delay = sensor_delay + actuator_delay

    # 1. Conventional Driver
    human_delay = 1.30
    d_react_conv = v0 * (human_delay + sys_delay)
    decel_conv = min(5.2, max_road_decel)
    d_brake_conv = (v0 ** 2) / (2.0 * decel_conv)
    d_stop_conv = d_react_conv + d_brake_conv
    t_stop_conv = human_delay + sys_delay + (v0 / decel_conv)
    margin_conv = initial_obstacle_dist - d_stop_conv
    outcome_conv = "SAFE STOP" if margin_conv >= 0.5 else f"COLLISION ({abs(margin_conv):.1f}m deficit)"

    # 2. Fixed-Threshold AEB
    trigger_dist_fixed = v0 * 1.8
    d_react_fixed = v0 * sys_delay
    decel_fixed = min(6.0, max_road_decel)
    d_brake_fixed = (v0 ** 2) / (2.0 * decel_fixed)
    d_stop_fixed = d_react_fixed + d_brake_fixed
    t_stop_fixed = sys_delay + (v0 / decel_fixed)
    
    if initial_obstacle_dist <= trigger_dist_fixed:
        actual_stop_dist_fixed = d_stop_fixed
    else:
        actual_stop_dist_fixed = (initial_obstacle_dist - trigger_dist_fixed) + d_stop_fixed

    margin_fixed = initial_obstacle_dist - actual_stop_dist_fixed
    outcome_fixed = "SAFE STOP" if margin_fixed >= 0.5 else f"COLLISION ({abs(margin_fixed):.1f}m deficit)"

    # 3. Proposed Adaptive AEB
    friction_factor = (0.85 / max(0.15, mu)) ** 0.5
    adaptive_trigger_ttc = (2.0 * friction_factor) + sys_delay
    trigger_dist_adapt = v0 * adaptive_trigger_ttc

    d_react_adapt = v0 * sys_delay
    decel_adapt = max_road_decel
    d_brake_adapt = (v0 ** 2) / (2.0 * decel_adapt)
    d_stop_adapt = d_react_adapt + d_brake_adapt
    t_stop_adapt = sys_delay + (v0 / decel_adapt)

    if initial_obstacle_dist <= trigger_dist_adapt:
        actual_stop_dist_adapt = d_stop_adapt
    else:
        actual_stop_dist_adapt = (initial_obstacle_dist - trigger_dist_adapt) + d_stop_adapt

    margin_adapt = initial_obstacle_dist - actual_stop_dist_adapt
    outcome_adapt = "SAFE STOP" if margin_adapt >= 0.5 else f"COLLISION ({abs(margin_adapt):.1f}m deficit)"

    data = [
        {
            "Braking Strategy": "1. Conventional Driver",
            "Response Time (s)": round(human_delay + sys_delay, 2),
            "Deceleration (m/s²)": round(decel_conv, 2),
            "Stopping Dist (m)": round(d_stop_conv, 1),
            "Braking Time (s)": round(t_stop_conv, 2),
            "Safety Margin (m)": round(margin_conv, 1),
            "Collision Outcome": outcome_conv
        },
        {
            "Braking Strategy": "2. Fixed-Threshold AEB",
            "Response Time (s)": round(sys_delay, 2),
            "Deceleration (m/s²)": round(decel_fixed, 2),
            "Stopping Dist (m)": round(d_stop_fixed, 1),
            "Braking Time (s)": round(t_stop_fixed, 2),
            "Safety Margin (m)": round(margin_fixed, 1),
            "Collision Outcome": outcome_fixed
        },
        {
            "Braking Strategy": "3. Proposed Adaptive AEB",
            "Response Time (s)": round(sys_delay, 2),
            "Deceleration (m/s²)": round(decel_adapt, 2),
            "Stopping Dist (m)": round(d_stop_adapt, 1),
            "Braking Time (s)": round(t_stop_adapt, 2),
            "Safety Margin (m)": round(margin_adapt, 1),
            "Collision Outcome": outcome_adapt
        }
    ]

    return pd.DataFrame(data)
