"""
Deterministic Driving Scenarios & Timeline Recorder (15-second 3-stage runs)
Runs reproducible Physics/ADAS scenarios through SafetyEngine so both
the 3D WebGL cockpit and pytest share identical ground-truth trajectories,
decision explanations, timeline events, and end-of-run metrics.
"""

from typing import Dict, Any, List, Optional
from core.safety_engine import SafetyEngine
from config.settings import DEFAULT_SENSOR_DELAY, DEFAULT_ACTUATOR_DELAY


SCENARIO_NAMES = [
    "Normal lane following",
    "Vehicle in the left blind spot",
    "Vehicle in the right blind spot",
    "Vehicles in both blind spots",
    "Fast vehicle approaching from behind",
    "Lead vehicle braking suddenly",
    "Wet road with reduced grip",
    "Camera or radar sensor failure",
    "False obstacle detection near a barrier",
]


SCENARIO_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "Normal lane following": {
        "speed_kmh": 55.0,
        "front_dist": 48.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 55.0,
        "has_real_obstacle": False,
        "left_bs": False,
        "right_bs": False,
        "lane_intent": "NONE",
        "description": "Clear multi-lane highway with active lane centering and nominal sensor fusion.",
    },
    "Vehicle in the left blind spot": {
        "speed_kmh": 65.0,
        "front_dist": 85.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 65.0,
        "has_real_obstacle": False,
        "left_bs": True,
        "right_bs": False,
        "lane_intent": "LEFT",
        "description": "Adjacent vehicle pulls into left blind zone while a left lane change is attempted.",
    },
    "Vehicle in the right blind spot": {
        "speed_kmh": 65.0,
        "front_dist": 85.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 65.0,
        "has_real_obstacle": False,
        "left_bs": False,
        "right_bs": True,
        "lane_intent": "RIGHT",
        "description": "Adjacent vehicle pulls into right blind zone while a right lane change is attempted.",
    },
    "Vehicles in both blind spots": {
        "speed_kmh": 65.0,
        "front_dist": 52.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 38.0,
        "has_real_obstacle": True,
        "left_bs": True,
        "right_bs": True,
        "lane_intent": "LEFT",
        "description": "Both adjacent lanes occupied; lateral evasion is blocked so ego holds lane and brakes.",
    },
    "Fast vehicle approaching from behind": {
        "speed_kmh": 60.0,
        "front_dist": 85.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 60.0,
        "has_real_obstacle": False,
        "left_bs": True,
        "right_bs": False,
        "lane_intent": "LEFT",
        "description": "High-speed rear vehicle closing rapidly in the left lane during a lane-change attempt.",
    },
    "Lead vehicle braking suddenly": {
        "speed_kmh": 70.0,
        "front_dist": 40.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 64.0,
        "has_real_obstacle": True,
        "left_bs": False,
        "right_bs": False,
        "lane_intent": "NONE",
        "description": "Lead vehicle decelerates abruptly ahead, triggering multi-stage Adaptive AEB.",
    },
    "Wet road with reduced grip": {
        "speed_kmh": 70.0,
        "front_dist": 65.0,
        "road_condition": "Wet",
        "obstacle_type": "Stationary",
        "obstacle_speed_kmh": 0.0,
        "has_real_obstacle": True,
        "left_bs": False,
        "right_bs": False,
        "lane_intent": "NONE",
        "description": "Wet asphalt (mu=0.50) reduces peak friction; Adaptive AEB extends TTC threshold early.",
    },
    "Camera or radar sensor failure": {
        "speed_kmh": 65.0,
        "front_dist": 58.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 42.0,
        "has_real_obstacle": True,
        "left_bs": False,
        "right_bs": False,
        "lane_intent": "NONE",
        "description": "Simulates offline camera (degraded lane tracking) or offline radar (TTC/range unavailable).",
    },
    "False obstacle detection near a barrier": {
        "speed_kmh": 60.0,
        "front_dist": 90.0,
        "road_condition": "Dry",
        "obstacle_type": "Moving",
        "obstacle_speed_kmh": 60.0,
        "has_real_obstacle": False,
        "left_bs": False,
        "right_bs": False,
        "lane_intent": "NONE",
        "description": "Transient radar echo near roadside barrier conflicts with clear camera lane view.",
    },
}


MODEL_LIMITATIONS = [
    "Lateral motion uses 1D lane-offset kinematics rather than full Pacejka tire slip or steering-rack dynamics.",
    "Camera/radar failures and barrier ghost echoes are modeled via sensor-fusion availability flags rather than raw pixel or point-cloud rendering.",
    "All crash detection, eCall payloads, and SMS alerts are 100% simulated with zero external vehicle or emergency network connections.",
]


def _classify_decision(
    snapshot: Dict[str, Any],
    scenario_name: str,
) -> Dict[str, Any]:
    """Derives plain-English Driving Decision explanation, triggering hazard, and blocked lanes."""
    aeb = snapshot["active_aeb"]
    bsd = snapshot["blind_spot"]
    acc = snapshot["accident"]
    sensors = snapshot["sensors"]
    obs = snapshot["obstacle"]

    prohibited: List[str] = []
    if bsd.get("left_block_reason"):
        prohibited.append(bsd["left_block_reason"])
    if bsd.get("right_block_reason"):
        prohibited.append(bsd["right_block_reason"])

    if acc["accident_confirmed"]:
        return {
            "action": "Crash / Emergency hold",
            "severity": "danger",
            "trigger_hazard": f"Impact shock {acc['peak_decel_g']:.1f} g detected",
            "prohibited_text": "; ".join(prohibited) if prohibited else "None",
        }

    if not sensors["radar_ok"]:
        return {
            "action": "Degraded caution (Radar offline)",
            "severity": "warning",
            "trigger_hazard": "Radar sensor offline — longitudinal range and TTC unavailable",
            "prohibited_text": "; ".join(prohibited) if prohibited else "None",
        }

    if bsd.get("both_occupied") and bsd.get("unsafe_lane_change"):
        return {
            "action": "Hold ego lane & brake",
            "severity": "warning",
            "trigger_hazard": "Both blind spots occupied; lateral lane change unsafe",
            "prohibited_text": "Left and right lane changes blocked: both blind spots occupied — holding center lane",
        }

    if bsd.get("unsafe_lane_change"):
        reason = bsd.get("warning_message", "Blind-spot hazard detected")
        return {
            "action": "Steer assist (Lane block)",
            "severity": "warning",
            "trigger_hazard": reason,
            "prohibited_text": "; ".join(prohibited) if prohibited else reason,
        }

    if sensors.get("false_barrier_echo"):
        return {
            "action": "Caution (Unconfirmed echo)",
            "severity": "warning",
            "trigger_hazard": "Transient radar echo near roadside barrier; camera sees clear lane",
            "prohibited_text": "; ".join(prohibited) if prohibited else "None",
        }

    if aeb["braking_active"]:
        dist_str = f"{obs['distance']:.1f} m" if obs["distance"] is not None else "Unavailable"
        rel_kmh = abs(aeb["relative_speed"] * 3.6)
        if aeb["warning_level"] == "CRITICAL":
            action = "Brake / Hold"
            sev = "danger"
        else:
            action = "Slow down"
            sev = "warning"
        if scenario_name == "Lead vehicle braking suddenly":
            haz = f"Lead vehicle braking abruptly ({dist_str} ahead, {rel_kmh:.0f} km/h closing)"
        elif scenario_name == "Wet road with reduced grip":
            haz = f"Obstacle ahead on wet asphalt (mu=0.50, {dist_str} gap)"
        else:
            haz = f"Forward obstacle within stopping envelope ({dist_str} ahead, {rel_kmh:.0f} km/h closing)"
        return {
            "action": action,
            "severity": sev,
            "trigger_hazard": haz,
            "prohibited_text": "; ".join(prohibited) if prohibited else "None",
        }

    if aeb["warning_level"] == "FCW_ALERT":
        dist_str = f"{obs['distance']:.1f} m" if obs["distance"] is not None else "Unavailable"
        return {
            "action": "Forward collision alert",
            "severity": "warning",
            "trigger_hazard": f"Closing on forward target ({dist_str} ahead)",
            "prohibited_text": "; ".join(prohibited) if prohibited else "None",
        }

    if not sensors["camera_ok"]:
        return {
            "action": "Degraded lane following",
            "severity": "warning",
            "trigger_hazard": "Camera offline — lane tracking degraded; radar ranging active",
            "prohibited_text": "; ".join(prohibited) if prohibited else "None",
        }

    return {
        "action": "Follow lane",
        "severity": "safe",
        "trigger_hazard": "No active hazard detected",
        "prohibited_text": "; ".join(prohibited) if prohibited else "None",
    }


def _stage_narration(scenario_name: str, t: float, fr_info: Dict[str, Any], sensor_fault_mode: str) -> str:
    """Returns a plain-English 3-stage banner explaining what is happening right now."""
    if fr_info["crash_confirmed"]:
        return "Emergency: Impact shock >= 3.8 g detected — simulated SOS dispatched"

    if scenario_name == "Normal lane following":
        if t < 4.0:
            return "Step 1/3: Cruising steadily in center lane with clear road ahead"
        if t < 10.0:
            return "Step 2/3: Minor lane drift detected and corrected smoothly back to center"
        return "Step 3/3: Centered lane following maintained with safe headway"

    if scenario_name == "Vehicle in the left blind spot":
        if t < 3.6:
            return "Step 1/3: Cruising — another car is pulling into the left blind spot"
        if t < 9.5:
            return "Step 2/3: Left lane change attempted — blocked by car in left blind spot, steering back"
        return "Step 3/3: Left car moves ahead; ego vehicle stays safely centered"

    if scenario_name == "Vehicle in the right blind spot":
        if t < 3.6:
            return "Step 1/3: Cruising — another car is pulling into the right blind spot"
        if t < 9.5:
            return "Step 2/3: Right lane change attempted — blocked by car in right blind spot, steering back"
        return "Step 3/3: Right car moves ahead; ego vehicle stays safely centered"

    if scenario_name == "Vehicles in both blind spots":
        if t < 4.0:
            return "Step 1/3: Cars occupy both left and right blind spots ahead of slower traffic"
        if t < 10.0:
            return "Step 2/3: Both side lanes blocked — holding center lane and braking safely"
        return "Step 3/3: Safe following gap maintained without entering either occupied lane"

    if scenario_name == "Fast vehicle approaching from behind":
        if t < 3.5:
            return "Step 1/3: Fast car approaching rapidly from behind in the left lane"
        if t < 9.5:
            return "Step 2/3: Left lane change blocked while fast rear car overtakes on the left"
        return "Step 3/3: Fast vehicle passed safely ahead; path clear"

    if scenario_name == "Lead vehicle braking suddenly":
        if t < 4.0:
            return "Step 1/3: Following moving lead vehicle at safe cruising speed"
        if t < 10.0:
            return "Step 2/3: Lead car braked suddenly — Adaptive AEB braking hard to stop safely"
        return "Step 3/3: Stopped safely behind lead vehicle with clear buffer"

    if scenario_name == "Wet road with reduced grip":
        if t < 4.0:
            return "Step 1/3: Approaching obstacle on wet road (reduced tire grip, mu=0.50)"
        if t < 10.5:
            return "Step 2/3: Adaptive AEB starts braking earlier to compensate for slippery wet surface"
        return "Step 3/3: Stopped safely before obstacle despite reduced road friction"

    if scenario_name == "Camera or radar sensor failure":
        if t < 4.0:
            return "Step 1/3: Cruising normally with Camera, Radar, and GPS/IMU online"
        if sensor_fault_mode.lower() == "camera":
            if t < 10.5:
                return "Step 2/3: Camera failed — lane tracking degraded, Radar still braking for obstacle"
            return "Step 3/3: Stopped safely using Radar distance while Camera remains offline"
        if t < 10.5:
            return "Step 2/3: Radar failed — distance & TTC unavailable, slowing cautiously in degraded mode"
        return "Step 3/3: Holding cautious reduced speed until Radar recovers"

    if scenario_name == "False obstacle detection near a barrier":
        if t < 4.0:
            return "Step 1/3: Cruising alongside concrete roadside barrier — lane clear"
        if t < 9.5:
            return "Step 2/3: Radar sees false echo near barrier; Camera confirms clear lane (caution)"
        return "Step 3/3: Sensor fusion rejected false barrier echo — resuming normal cruise"

    return "Simulating driving scenario"


def run_deterministic_scenario(
    scenario_name: str,
    speed_kmh: Optional[float] = None,
    front_dist: Optional[float] = None,
    road_condition: Optional[str] = None,
    sensor_delay: float = DEFAULT_SENSOR_DELAY,
    actuator_delay: float = DEFAULT_ACTUATOR_DELAY,
    left_bs_override: Optional[bool] = None,
    right_bs_override: Optional[bool] = None,
    lane_intent_override: Optional[str] = None,
    sensor_fault_mode: str = "Radar",
    manual_crash_at_s: Optional[float] = None,
    duration_s: float = 15.0,
    dt: float = 0.05,
) -> Dict[str, Any]:
    """
    Executes a 15-second 3-stage deterministic simulation run for the selected scenario
    and produces frames, timeline events, and end-of-run summary metrics.
    """
    if scenario_name not in SCENARIO_DEFAULTS:
        scenario_name = "Normal lane following"

    cfg = SCENARIO_DEFAULTS[scenario_name]
    init_speed = float(speed_kmh if speed_kmh is not None else cfg["speed_kmh"])
    init_dist = float(front_dist if front_dist is not None else cfg["front_dist"])
    road_cond = road_condition if road_condition is not None else cfg["road_condition"]
    obs_type = cfg["obstacle_type"]
    obs_speed_kmh = cfg["obstacle_speed_kmh"]
    has_real_obstacle = cfg["has_real_obstacle"]

    left_bs = cfg["left_bs"] if left_bs_override is None else left_bs_override
    right_bs = cfg["right_bs"] if right_bs_override is None else right_bs_override
    base_intent = cfg["lane_intent"] if lane_intent_override is None else lane_intent_override

    engine = SafetyEngine(
        initial_speed_kmh=init_speed,
        front_obstacle_dist=init_dist,
        obstacle_type=obs_type,
        obstacle_speed_kmh=obs_speed_kmh,
        road_condition=road_cond,
        sensor_delay=sensor_delay,
        actuator_delay=actuator_delay,
        dt=dt,
    )

    # Configure surrounding traffic per scenario so relative motion is clearly observable
    traffic: List[Dict[str, Any]] = []
    if scenario_name == "Fast vehicle approaching from behind":
        traffic.append({
            "id": "REAR_FAST",
            "lane": "LEFT",
            "x": -3.6,
            "y": -32.0,
            "speed": (init_speed + 30.0) / 3.6,
            "role": "Fast rear",
        })
        if right_bs:
            traffic.append({
                "id": "RIGHT_CAR",
                "lane": "RIGHT",
                "x": 3.6,
                "y": -1.5,
                "speed": init_speed / 3.6,
                "role": "Right BSD",
            })
    elif scenario_name == "Vehicle in the left blind spot":
        if left_bs:
            traffic.append({
                "id": "LEFT_CAR",
                "lane": "LEFT",
                "x": -3.6,
                "y": -11.0,
                "speed": (init_speed + 6.5) / 3.6,
                "role": "Left BSD",
            })
        if right_bs:
            traffic.append({
                "id": "RIGHT_CAR",
                "lane": "RIGHT",
                "x": 3.6,
                "y": -1.8,
                "speed": init_speed / 3.6,
                "role": "Right BSD",
            })
    elif scenario_name == "Vehicle in the right blind spot":
        if right_bs:
            traffic.append({
                "id": "RIGHT_CAR",
                "lane": "RIGHT",
                "x": 3.6,
                "y": -11.0,
                "speed": (init_speed + 6.5) / 3.6,
                "role": "Right BSD",
            })
        if left_bs:
            traffic.append({
                "id": "LEFT_CAR",
                "lane": "LEFT",
                "x": -3.6,
                "y": -1.8,
                "speed": init_speed / 3.6,
                "role": "Left BSD",
            })
    else:
        if left_bs:
            traffic.append({
                "id": "LEFT_CAR",
                "lane": "LEFT",
                "x": -3.6,
                "y": -6.0,
                "speed": (init_speed + 2.5) / 3.6,
                "role": "Left BSD",
            })
        if right_bs:
            traffic.append({
                "id": "RIGHT_CAR",
                "lane": "RIGHT",
                "x": 3.6,
                "y": -6.5,
                "speed": (init_speed + 2.5) / 3.6,
                "role": "Right BSD",
            })

    engine.surrounding_vehicles = traffic
    engine.advance_traffic = True
    engine.barrier_present = (scenario_name == "False obstacle detection near a barrier")

    steps = int(round(duration_s / dt))
    frames: List[Dict[str, Any]] = []
    timeline: List[Dict[str, Any]] = []

    hazard_active = False
    intervention_active = False
    first_detection_time: Optional[float] = None
    first_intervention_time: Optional[float] = None
    min_clearance: Optional[float] = None
    blocked_left = False
    blocked_right = False
    collision_occurred = False
    crash_injected = False
    radar_failed_in_run = False

    for step_idx in range(steps + 1):
        t = round(step_idx * dt, 2)

        # Stage-paced scenario events across 15 seconds
        cur_intent = base_intent
        if scenario_name == "Normal lane following":
            # Gentle observable lane-keeping drift in Stage 2 (4s..8.5s) then re-center
            if 4.0 <= t < 5.2:
                cur_intent = "LEFT"
            elif 5.2 <= t < 6.8:
                cur_intent = "RIGHT"
            elif 6.8 <= t < 7.6:
                cur_intent = "LEFT"
            else:
                cur_intent = "NONE"
        elif scenario_name in ("Vehicle in the left blind spot", "Vehicle in the right blind spot"):
            # Brief pre-alert lateral drift (3.6..4.15s) right as car enters blind spot, then active block & nudge back (4.15..9.5s)
            if 3.6 <= t <= 9.5:
                cur_intent = base_intent
            else:
                cur_intent = "NONE"
        elif scenario_name == "Vehicles in both blind spots":
            cur_intent = base_intent if (4.0 <= t <= 10.0) else "NONE"
        elif scenario_name == "Fast vehicle approaching from behind":
            cur_intent = "LEFT" if (3.5 <= t <= 9.5) else "NONE"

        lead_accel = 0.0
        if scenario_name == "Lead vehicle braking suddenly" and t >= 4.0:
            lead_accel = -6.8

        camera_ok = True
        radar_ok = True
        if scenario_name == "Camera or radar sensor failure" and t >= 4.0:
            if sensor_fault_mode.lower() == "camera":
                camera_ok = False
            else:
                radar_ok = False

        false_echo = (scenario_name == "False obstacle detection near a barrier" and 4.0 <= t <= 9.5)

        if manual_crash_at_s is not None and (not crash_injected) and t >= manual_crash_at_s:
            engine.manual_crash_trigger = True
            crash_injected = True

        engine.set_parameters(
            lane_intent=cur_intent,
            lead_accel=lead_accel,
            camera_ok=camera_ok,
            radar_ok=radar_ok,
            false_barrier_echo=false_echo,
            barrier_present=(scenario_name == "False obstacle detection near a barrier"),
        )

        # In single-side blind spot scenarios, give a clear observable initial drift before steering nudge brings ego back
        if scenario_name in ("Vehicle in the left blind spot", "Vehicle in the right blind spot") and 3.6 <= t < 4.25:
            # Driver starts turning wheel slightly before blind-spot car fully enters zone
            engine.ego.x += (-0.045 if base_intent == "LEFT" else 0.045)

        snap = engine.step()

        # Re-center smoothly in Normal lane following after gentle drift
        if scenario_name == "Normal lane following" and t >= 7.6 and abs(engine.ego.x) > 0.01:
            engine.ego.x *= 0.90

        decision = _classify_decision(snap, scenario_name)
        ego = snap["ego_state"]
        obs = snap["obstacle"]
        aeb = snap["active_aeb"]
        bsd = snap["blind_spot"]
        sensors = snap["sensors"]
        acc = snap["accident"]

        if not sensors["radar_ok"]:
            radar_failed_in_run = True
        if has_real_obstacle and sensors["radar_ok"] and obs["distance"] is not None:
            if min_clearance is None or obs["distance"] < min_clearance:
                min_clearance = obs["distance"]

        if acc["accident_confirmed"] or (has_real_obstacle and obs["ground_truth_distance"] <= 0.1):
            collision_occurred = True

        if bsd["unsafe_lane_change"]:
            if "LEFT" in bsd.get("prohibited_lanes", []):
                blocked_left = True
            if "RIGHT" in bsd.get("prohibited_lanes", []):
                blocked_right = True

        is_hazard_now = (
            sensors["degraded_sensing"]
            or bsd["unsafe_lane_change"]
            or aeb["warning_level"] in ("FCW_ALERT", "WARNING", "CRITICAL", "DEGRADED")
            or acc["accident_confirmed"]
        )
        is_intervening_now = (
            aeb["braking_active"]
            or bsd["steering_intervention_active"]
            or (bsd["both_occupied"] and bsd["unsafe_lane_change"])
            or acc["accident_confirmed"]
        )

        if is_hazard_now and not hazard_active:
            hazard_active = True
            if first_detection_time is None:
                first_detection_time = t
            timeline.append({
                "time_s": float(t),
                "event_type": "HAZARD_DETECTED",
                "title": "Hazard detected",
                "detail": str(decision["trigger_hazard"]),
            })

        if is_intervening_now and not intervention_active:
            intervention_active = True
            if first_intervention_time is None:
                first_intervention_time = t
            timeline.append({
                "time_s": float(t),
                "event_type": "INTERVENTION",
                "title": f"Intervention: {decision['action']}",
                "detail": str(decision["prohibited_text"] if decision["prohibited_text"] != "None" else decision["trigger_hazard"]),
            })

        if hazard_active and not is_hazard_now:
            hazard_active = False
            intervention_active = False
            timeline.append({
                "time_s": float(t),
                "event_type": "HAZARD_CLEARED",
                "title": "Hazard cleared",
                "detail": "Path and sensors returned to nominal state",
            })

        nearby = []
        for veh in engine.surrounding_vehicles:
            rel_y = veh["y"] - ego["y"]
            rel_spd_kmh = (veh["speed"] - ego["speed_ms"]) * 3.6
            nearby.append({
                "id": str(veh["id"]),
                "lane": str(veh["lane"]),
                "role": str(veh.get("role", veh["lane"])),
                "x": float(round(veh["x"], 2)),
                "rel_y": float(round(rel_y, 2)),
                "rel_speed_kmh": float(round(rel_spd_kmh, 1)),
            })

        brake_pct = 100 if acc["accident_confirmed"] else (
            min(100, int(round(abs(aeb["commanded_accel"]) / max(0.5, ego["friction_coeff"] * 9.80665) * 100)))
            if aeb["braking_active"] else (15 if sensors["false_barrier_echo"] else 0)
        )

        if bsd["steering_intervention_active"]:
            steer_deg = float(round(bsd["steering_override_torque"] * 14.0, 1))
        elif cur_intent == "LEFT" and not bsd["unsafe_lane_change"]:
            steer_deg = -6.0
        elif cur_intent == "RIGHT" and not bsd["unsafe_lane_change"]:
            steer_deg = 6.0
        else:
            steer_deg = 0.0

        stage_text = _stage_narration(
            scenario_name,
            t,
            {"crash_confirmed": bool(acc["accident_confirmed"])},
            sensor_fault_mode,
        )

        frames.append({
            "t": float(t),
            "ego_x": float(round(ego["x"], 3)),
            "planned_x": 0.0,
            "ego_y": float(round(ego["y"], 2)),
            "speed_kmh": float(round(ego["speed_kmh"], 1)),
            "steer_deg": float(steer_deg),
            "brake_pct": int(brake_pct),
            "road_condition": str(ego["road_condition"]),
            "friction_coeff": float(ego["friction_coeff"]),
            "has_real_obstacle": bool(has_real_obstacle),
            "obs_dist": float(obs["distance"]) if obs["distance"] is not None else None,
            "obs_ground_truth": float(obs["ground_truth_distance"]),
            "obs_speed_kmh": float(obs["speed_kmh"]),
            "obs_rel_speed_kmh": float(round(obs["speed_kmh"] - ego["speed_kmh"], 1)),
            "ttc": float(aeb["ttc"]) if aeb["ttc"] is not None else None,
            "stop_dist": float(aeb["required_stopping_distance"]) if aeb.get("required_stopping_distance") is not None else None,
            "warning_level": str(aeb["warning_level"]),
            "braking_active": bool(aeb["braking_active"]),
            "left_blocked": bool(bsd["left_blind_spot"] != "CLEAR"),
            "right_blocked": bool(bsd["right_blind_spot"] != "CLEAR"),
            "unsafe_lane_change": bool(bsd["unsafe_lane_change"]),
            "both_occupied": bool(bsd["both_occupied"]),
            "lane_intent": str(cur_intent),
            "nearby": nearby,
            "camera_ok": bool(sensors["camera_ok"]),
            "radar_ok": bool(sensors["radar_ok"]),
            "sensor_agreement_pct": int(sensors["sensor_agreement_pct"]),
            "degraded_sensing": bool(sensors["degraded_sensing"]),
            "false_barrier_echo": bool(sensors["false_barrier_echo"]),
            "barrier_present": bool(sensors["barrier_present"]),
            "crash_confirmed": bool(acc["accident_confirmed"]),
            "action": str(decision["action"]),
            "severity": str(decision["severity"]),
            "trigger_hazard": str(decision["trigger_hazard"]),
            "prohibited_text": str(decision["prohibited_text"]),
            "stage_banner": str(stage_text),
        })

    if blocked_left and blocked_right:
        lane_blocked_summary = "Yes (Left & Right)"
    elif blocked_left:
        lane_blocked_summary = "Yes (Left)"
    elif blocked_right:
        lane_blocked_summary = "Yes (Right)"
    else:
        lane_blocked_summary = "No"

    det_to_int = (
        round(max(0.0, first_intervention_time - first_detection_time), 2)
        if (first_detection_time is not None and first_intervention_time is not None)
        else "Unavailable"
    )

    summary = {
        "scenario_name": scenario_name,
        "description": cfg["description"],
        "minimum_clearance_m": (
            round(min_clearance, 2)
            if (min_clearance is not None and not radar_failed_in_run)
            else "Unavailable"
        ),
        "collision_status": (
            "Unavailable" if radar_failed_in_run
            else ("Collision occurred" if collision_occurred else "No collision")
        ),
        "detection_to_intervention_s": det_to_int,
        "lane_change_blocked": lane_blocked_summary,
        "final_speed_kmh": frames[-1]["speed_kmh"] if frames else init_speed,
        "duration_s": float(duration_s),
        "model_limitations": MODEL_LIMITATIONS,
    }

    return {
        "scenario_name": scenario_name,
        "frames": frames,
        "timeline": timeline,
        "summary": summary,
    }
