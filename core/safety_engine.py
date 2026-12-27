"""
Central Automotive Safety Engine
Orchestrates Vehicle Dynamics, AEB Strategies, Blind-Spot Prevention,
and Accident Detection into an integrated automotive loop.
"""

from typing import Dict, Any, List, Optional
import numpy as np
from core.vehicle_dynamics import VehicleDynamics
from core.aeb_controller import (
    ConventionalDriverBraking,
    FixedThresholdAEB,
    ProposedAdaptiveAEB
)
from core.blindspot_controller import BlindSpotController
from core.accident_detector import AccidentDetector
from core.emergency_alert import EmergencyAlertSystem
from config.settings import DEFAULT_SENSOR_DELAY, DEFAULT_ACTUATOR_DELAY


class SafetyEngine:
    """
    Central real-time controller coordinating all ADAS modules:
    - Module 1: Adaptive AEB (with parallel evaluation of Conventional and Fixed-threshold strategies)
    - Module 2: Blind-Spot Accident Prevention (BSD & LCA)
    - Module 3: Automatic Accident Detection & Emergency Alert (AADEAS)
    """

    def __init__(
        self,
        initial_speed_kmh: float = 60.0,
        front_obstacle_dist: float = 45.0,
        obstacle_type: str = "Stationary",
        obstacle_speed_kmh: float = 0.0,
        road_condition: str = "Dry",
        sensor_delay: float = DEFAULT_SENSOR_DELAY,
        actuator_delay: float = DEFAULT_ACTUATOR_DELAY,
        aeb_strategy: str = "Proposed Adaptive AEB",
        dt: float = 0.05
    ):
        self.dt = dt
        self.simulation_time = 0.0
        self.is_active = True
        self.aeb_strategy = aeb_strategy

        # Vehicle Dynamics
        self.ego = VehicleDynamics(
            initial_speed_kmh=initial_speed_kmh,
            road_condition=road_condition,
            sensor_delay=sensor_delay,
            actuator_delay=actuator_delay,
            dt=dt
        )

        # Obstacle state
        self.obstacle_type = obstacle_type
        self.obstacle_speed = (obstacle_speed_kmh / 3.6) if obstacle_type == "Moving" else 0.0
        self.obstacle_y = front_obstacle_dist  # Relative front distance
        self.front_obstacle_dist = front_obstacle_dist

        # Safety Controllers
        self.conventional_aeb = ConventionalDriverBraking()
        self.fixed_aeb = FixedThresholdAEB()
        self.adaptive_aeb = ProposedAdaptiveAEB()
        self.bsd_controller = BlindSpotController()
        self.accident_detector = AccidentDetector(dt=dt)
        self.emergency_alert = EmergencyAlertSystem()

        # Surrounding traffic list for blind spot
        self.surrounding_vehicles: List[Dict[str, Any]] = []

        # Lane change intent ('NONE', 'LEFT', 'RIGHT')
        self.driver_lane_intent = "NONE"
        self.enable_steering_intervention = True
        self.manual_crash_trigger = False

        # Sensor health & scenario physics extensions
        self.camera_ok = True
        self.radar_ok = True
        self.false_barrier_echo = False
        self.barrier_present = False
        self.lead_accel = 0.0
        self.advance_traffic = False

        # Metrics & Log history
        self.telemetry_history: List[Dict[str, Any]] = []

    def set_parameters(
        self,
        speed_kmh: Optional[float] = None,
        front_dist: Optional[float] = None,
        road_condition: Optional[str] = None,
        sensor_delay: Optional[float] = None,
        actuator_delay: Optional[float] = None,
        obstacle_type: Optional[str] = None,
        obstacle_speed_kmh: Optional[float] = None,
        aeb_strategy: Optional[str] = None,
        lane_intent: Optional[str] = None,
        enable_steering_intervention: Optional[bool] = None,
        camera_ok: Optional[bool] = None,
        radar_ok: Optional[bool] = None,
        false_barrier_echo: Optional[bool] = None,
        barrier_present: Optional[bool] = None,
        lead_accel: Optional[float] = None,
        advance_traffic: Optional[bool] = None
    ):
        """Update live simulation parameters from dashboard controls."""
        if road_condition is not None:
            self.ego.set_road_condition(road_condition)
        if sensor_delay is not None:
            self.ego.sensor_delay = sensor_delay
        if actuator_delay is not None:
            self.ego.actuator_delay = actuator_delay
        if obstacle_type is not None:
            self.obstacle_type = obstacle_type
            if obstacle_type == "Stationary":
                self.obstacle_speed = 0.0
        if obstacle_speed_kmh is not None and self.obstacle_type == "Moving":
            self.obstacle_speed = obstacle_speed_kmh / 3.6
        if aeb_strategy is not None:
            self.aeb_strategy = aeb_strategy
        if lane_intent is not None:
            self.driver_lane_intent = lane_intent
        if enable_steering_intervention is not None:
            self.enable_steering_intervention = enable_steering_intervention
        if camera_ok is not None:
            self.camera_ok = camera_ok
        if radar_ok is not None:
            self.radar_ok = radar_ok
        if false_barrier_echo is not None:
            self.false_barrier_echo = false_barrier_echo
        if barrier_present is not None:
            self.barrier_present = barrier_present
        if lead_accel is not None:
            self.lead_accel = lead_accel
        if advance_traffic is not None:
            self.advance_traffic = advance_traffic

    def set_emergency_contact(self, name: str, phone: str):
        """Update driver emergency family contact details for simulated SMS."""
        self.emergency_alert.set_emergency_contact(name, phone)

    def update_initial_conditions(self, speed_kmh: float, front_dist: float):
        """Update speed and obstacle distance when idle or re-arming."""
        self.front_obstacle_dist = front_dist
        self.obstacle_y = self.ego.y + front_dist
        self.ego.speed = speed_kmh / 3.6
        self.ego.initial_speed = self.ego.speed
        self.ego.is_stopped = False

    def rearm_scenario(self, initial_speed_kmh: float = 80.0, front_dist: float = 50.0):
        """
        Rearm a new scenario run without clearing previous telemetry history.
        Allows continuous repeating approach & braking runs to execute smoothly,
        generating live dynamic telemetry graphs!
        """
        self.front_obstacle_dist = front_dist
        self.obstacle_y = front_dist
        self.ego.speed = initial_speed_kmh / 3.6
        self.ego.initial_speed = self.ego.speed
        self.ego.acceleration = 0.0
        self.ego.target_acceleration = 0.0
        self.ego.is_stopped = False
        self.ego.y = 0.0
        self.ego.actuator_delay_buffer.clear()

        # Reset latches and detector states
        self.conventional_aeb.danger_perceived = False
        self.conventional_aeb.reaction_timer = 0.0
        self.fixed_aeb.braking_latched = False
        self.adaptive_aeb.braking_latched = False
        self.adaptive_aeb.active_latch_stage = "None"
        self.accident_detector.reset()
        self.emergency_alert.reset()
        self.manual_crash_trigger = False

        # Keep rolling history window for smooth streaming graphs
        if len(self.telemetry_history) > 150:
            self.telemetry_history = self.telemetry_history[-150:]

    def step(self) -> Dict[str, Any]:
        """
        Execute one discrete simulation tick (dt seconds).
        Integrates kinematics, safety algorithms, accident detection, and alert systems.
        """
        if not self.is_active:
            return self.get_latest_snapshot()

        self.simulation_time += self.dt

        # 1. Update front obstacle motion if moving (supports sudden lead braking)
        if self.obstacle_type == "Moving":
            if self.lead_accel != 0.0:
                self.obstacle_speed = max(0.0, self.obstacle_speed + self.lead_accel * self.dt)
            self.obstacle_y += self.obstacle_speed * self.dt

        # Advance adjacent traffic if dynamic scenario progression is enabled
        if self.advance_traffic:
            for veh in self.surrounding_vehicles:
                veh["y"] += veh["speed"] * self.dt

        # Distance from ego front bumper to obstacle
        rel_front_dist = max(0.0, self.obstacle_y - self.ego.y)

        # 2. Parallel evaluation of all three AEB strategies for benchmarking
        conv_eval = self.conventional_aeb.evaluate(
            self.ego.speed, self.ego.y, self.obstacle_speed, self.obstacle_y,
            self.ego.friction_coeff, self.dt
        )
        fixed_eval = self.fixed_aeb.evaluate(
            self.ego.speed, self.ego.y, self.obstacle_speed, self.obstacle_y,
            self.ego.friction_coeff, self.dt
        )
        adapt_eval = self.adaptive_aeb.evaluate(
            self.ego.speed, self.ego.y, self.obstacle_speed, self.obstacle_y,
            self.ego.friction_coeff, self.ego.sensor_delay, self.ego.actuator_delay, self.dt
        )

        # Select active braking acceleration based on selected strategy
        if self.aeb_strategy == "Proposed Adaptive AEB":
            active_aeb_eval = dict(adapt_eval)
        elif self.aeb_strategy == "Fixed-Threshold AEB":
            active_aeb_eval = dict(fixed_eval)
        else:
            active_aeb_eval = dict(conv_eval)

        # Handle degraded sensing modes cleanly without inventing sensor values
        if not self.radar_ok:
            active_aeb_eval["ttc"] = None
            active_aeb_eval["required_stopping_distance"] = None
            active_aeb_eval["warning_level"] = "DEGRADED"
            active_aeb_eval["braking_stage"] = "Degraded Caution (Radar offline)"
            active_aeb_eval["braking_active"] = bool(self.ego.speed > 7.5)
            active_aeb_eval["commanded_accel"] = -1.5 if self.ego.speed > 7.5 else 0.0
        elif self.false_barrier_echo:
            # Transient ghost echo near barrier: Camera sees lane clear, Radar flags phantom
            active_aeb_eval["warning_level"] = "FCW_ALERT"
            active_aeb_eval["braking_stage"] = "Sensor Conflict (Barrier Echo)"
            active_aeb_eval["braking_active"] = False
            active_aeb_eval["commanded_accel"] = -0.6 if self.ego.speed > 9.0 else 0.0

        # Command acceleration to ego vehicle dynamics
        self.ego.command_acceleration(active_aeb_eval["commanded_accel"])

        # 3. Evaluate Blind-Spot & Lane Change Assist
        bsd_eval = self.bsd_controller.evaluate(
            ego_speed=self.ego.speed,
            ego_x=self.ego.x,
            ego_y=self.ego.y,
            driver_lane_change_intent=self.driver_lane_intent,
            surrounding_vehicles=self.surrounding_vehicles,
            enable_steering_intervention=self.enable_steering_intervention
        )

        # Apply steering intervention if active, hold lane if unsafe/both occupied, else driver intent
        steering_cmd = 0.0
        if bsd_eval["steering_intervention_active"]:
            steering_cmd = bsd_eval["steering_override_torque"]
        elif bsd_eval["unsafe_lane_change"]:
            # Hold ego lane center without turning into any occupied blind spot
            steering_cmd = -0.3 * self.ego.x
        elif self.driver_lane_intent == "LEFT":
            steering_cmd = -0.4  # Steer left
        elif self.driver_lane_intent == "RIGHT":
            steering_cmd = 0.4   # Steer right

        # Advance ego vehicle dynamics
        self.ego.step(steering_command=steering_cmd)

        # 4. Accident Detection & Crash Sensing
        accident_eval = self.accident_detector.evaluate(
            current_speed=self.ego.speed,
            acceleration=self.ego.acceleration,
            distance_to_obstacle=rel_front_dist,
            simulated_crash_trigger=self.manual_crash_trigger,
            road_friction=self.ego.friction_coeff
        )
        self.manual_crash_trigger = False  # Reset one-shot trigger

        # 5. Automated Emergency Alert Trigger
        if accident_eval["accident_confirmed"] and not self.emergency_alert.alert_generated:
            self.emergency_alert.trigger_sos_alert(
                crash_data=accident_eval,
                road_condition=self.ego.road_condition,
                current_speed_kmh=self.ego.speed * 3.6
            )

        # Sensor agreement & degraded sensing status
        degraded_reasons = []
        if not self.camera_ok:
            degraded_reasons.append("Camera offline: lane tracking degraded")
        if not self.radar_ok:
            degraded_reasons.append("Radar offline: range and TTC unavailable")
        if self.false_barrier_echo:
            degraded_reasons.append("Camera-radar disagreement: unconfirmed barrier echo")

        if not self.radar_ok:
            sensor_agreement = 46
        elif not self.camera_ok:
            sensor_agreement = 54
        elif self.false_barrier_echo:
            sensor_agreement = 51
        elif self.ego.road_condition == "Slippery":
            sensor_agreement = 78
        elif self.ego.road_condition == "Wet":
            sensor_agreement = 86
        else:
            sensor_agreement = 93

        # Compile full system snapshot
        snapshot = {
            "time": round(self.simulation_time, 2),
            "ego_state": self.ego.get_state(),
            "obstacle": {
                "distance": round(rel_front_dist, 2) if self.radar_ok else None,
                "ground_truth_distance": round(rel_front_dist, 2),
                "speed_kmh": round(self.obstacle_speed * 3.6, 1),
                "type": self.obstacle_type,
                "y": round(self.obstacle_y, 2)
            },
            "sensors": {
                "camera_ok": self.camera_ok,
                "radar_ok": self.radar_ok,
                "gps_imu_ok": True,
                "sensor_agreement_pct": sensor_agreement,
                "degraded_sensing": (not self.camera_ok) or (not self.radar_ok) or self.false_barrier_echo,
                "degraded_reasons": degraded_reasons,
                "false_barrier_echo": self.false_barrier_echo,
                "barrier_present": self.barrier_present,
            },
            "active_aeb": active_aeb_eval,
            "comparison": {
                "conventional": conv_eval,
                "fixed": fixed_eval,
                "adaptive": adapt_eval
            },
            "blind_spot": bsd_eval,
            "accident": accident_eval,
            "emergency_alert": self.emergency_alert.get_alert_summary(),
            "safe_stop_verified": (self.ego.is_stopped and rel_front_dist >= 0.5)
        }

        self.telemetry_history.append(snapshot)
        return snapshot

    def get_latest_snapshot(self) -> Dict[str, Any]:
        """Returns the most recent simulation state."""
        if self.telemetry_history:
            return self.telemetry_history[-1]
        return self.step()

    def reset(self, initial_speed_kmh: float = 60.0, front_dist: float = 45.0):
        """Reset the full simulation to initial test conditions."""
        self.simulation_time = 0.0
        self.is_active = True
        self.front_obstacle_dist = front_dist
        self.obstacle_y = front_dist
        self.ego = VehicleDynamics(
            initial_speed_kmh=initial_speed_kmh,
            road_condition=self.ego.road_condition,
            sensor_delay=self.ego.sensor_delay,
            actuator_delay=self.ego.actuator_delay,
            dt=self.dt
        )
        self.conventional_aeb = ConventionalDriverBraking()
        self.fixed_aeb = FixedThresholdAEB()
        self.adaptive_aeb = ProposedAdaptiveAEB()
        self.bsd_controller = BlindSpotController()
        self.accident_detector.reset()
        self.emergency_alert.reset()
        self.driver_lane_intent = "NONE"
        self.manual_crash_trigger = False
        self.telemetry_history.clear()
