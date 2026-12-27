"""
Automatic Emergency Braking (AEB) Controllers
Implements three braking strategies:
1. Conventional Driver Braking (human reaction delay, fixed modest braking)
2. Fixed-Threshold AEB (hardcoded TTC/distance thresholds, static deceleration)
3. Proposed Adaptive Intelligent AEB (road friction adaptive, multi-stage warning & braking, delay compensation)
"""

from typing import Dict, Any, Tuple
import numpy as np
from config.settings import (
    GRAVITY,
    FIXED_AEB_DECELERATION,
    FIXED_AEB_TTC_THRESHOLD,
    TTC_FCW_THRESHOLD,
    TTC_STAGE1_BRAKE,
    TTC_STAGE2_BRAKE,
    SAFETY_BUFFER_DISTANCE,
    HUMAN_REACTION_TIME
)


class BaseAEBController:
    """Base interface for collision calculation and braking strategies."""
    
    @staticmethod
    def calculate_relative_kinematics(
        ego_speed: float,
        ego_y: float,
        obstacle_speed: float,
        obstacle_y: float
    ) -> Dict[str, float]:
        """
        Calculates distance, relative velocity, and Time-to-Collision (TTC).
        Distance = obstacle_y - ego_y - vehicle_margin
        Relative speed = ego_speed - obstacle_speed (positive if closing)
        """
        distance = max(0.0, obstacle_y - ego_y)
        relative_speed = ego_speed - obstacle_speed  # Closing speed (m/s)

        if relative_speed > 0.05 and distance > 0.0:
            ttc = distance / relative_speed
        elif distance <= 0.0:
            ttc = 0.0
        else:
            ttc = 999.0  # Diverging or identical speed

        return {
            "distance": distance,
            "relative_speed": relative_speed,
            "ttc": ttc
        }


class ConventionalDriverBraking(BaseAEBController):
    """
    Simulates human driver braking without automated assistance:
    - Involves human perception and reaction time (typically 1.2s - 1.5s).
    - Braking only begins after the driver perceives danger (e.g., TTC < 1.5s).
    - Deceleration is limited to typical human pedal pressure (~4.5 - 6.0 m/s^2).
    """

    def __init__(self, human_reaction_time: float = HUMAN_REACTION_TIME):
        self.reaction_time = human_reaction_time
        self.reaction_timer = 0.0
        self.danger_perceived = False

    def evaluate(
        self,
        ego_speed: float,
        ego_y: float,
        obstacle_speed: float,
        obstacle_y: float,
        friction_coeff: float,
        dt: float
    ) -> Dict[str, Any]:
        kin = self.calculate_relative_kinematics(ego_speed, ego_y, obstacle_speed, obstacle_y)
        ttc = kin["ttc"]
        distance = kin["distance"]

        # Human recognizes danger late (TTC <= 1.6s)
        if ttc <= 1.6 and distance > 0 and ego_speed > 0.5:
            self.danger_perceived = True
            self.reaction_timer += dt
        else:
            self.reaction_timer = 0.0
            self.danger_perceived = False

        braking_active = False
        requested_accel = 0.0

        if self.danger_perceived and self.reaction_timer >= self.reaction_time:
            # Human hits brake pedal
            braking_active = True
            # Human max panic decel is ~5.5 m/s^2 or friction limit
            max_avail_decel = friction_coeff * GRAVITY
            requested_accel = -min(5.5, max_avail_decel)

        return {
            "strategy": "Conventional Driver",
            "distance": round(distance, 2),
            "relative_speed": round(kin["relative_speed"], 2),
            "ttc": round(ttc, 2),
            "warning_level": "CRITICAL" if self.danger_perceived else "SAFE",
            "braking_active": braking_active,
            "braking_stage": "Driver Panic Braking" if braking_active else "None",
            "commanded_accel": round(requested_accel, 2),
            "collision_risk": "HIGH" if (ttc < 1.5 and not braking_active) else ("MODERATE" if ttc < 2.5 else "LOW")
        }


class FixedThresholdAEB(BaseAEBController):
    """
    Standard first-generation rule-based AEB:
    - Fixed TTC threshold (e.g. 1.8 seconds).
    - Ignores road surface friction (applies static 6.0 m/s^2 deceleration).
    - On slippery/wet roads, wheels lock up or skid because available grip is lower than 6 m/s^2.
    """

    def __init__(
        self,
        ttc_threshold: float = FIXED_AEB_TTC_THRESHOLD,
        braking_decel: float = FIXED_AEB_DECELERATION
    ):
        self.ttc_threshold = ttc_threshold
        self.fixed_deceleration = braking_decel
        self.braking_latched = False

    def evaluate(
        self,
        ego_speed: float,
        ego_y: float,
        obstacle_speed: float,
        obstacle_y: float,
        friction_coeff: float,
        dt: float
    ) -> Dict[str, Any]:
        kin = self.calculate_relative_kinematics(ego_speed, ego_y, obstacle_speed, obstacle_y)
        ttc = kin["ttc"]
        distance = kin["distance"]

        if ego_speed <= 0.05:
            self.braking_latched = False

        braking_active = False
        warning_level = "SAFE"
        commanded_accel = 0.0
        braking_stage = "None"

        if (ttc <= self.ttc_threshold or self.braking_latched) and distance > 0 and ego_speed > 0.05:
            braking_active = True
            self.braking_latched = True
            warning_level = "CRITICAL"
            braking_stage = "Fixed Auto-Braking"
            
            # Deceleration clamped by physical friction
            max_road_decel = friction_coeff * GRAVITY
            commanded_accel = -min(self.fixed_deceleration, max_road_decel)
        elif ttc <= self.ttc_threshold + 0.8:
            warning_level = "WARNING"

        return {
            "strategy": "Fixed-Threshold AEB",
            "distance": round(distance, 2),
            "relative_speed": round(kin["relative_speed"], 2),
            "ttc": round(ttc, 2),
            "warning_level": warning_level,
            "braking_active": braking_active,
            "braking_stage": braking_stage,
            "commanded_accel": round(commanded_accel, 2),
            "collision_risk": "HIGH" if ttc < 1.5 else ("MODERATE" if ttc < 2.5 else "LOW")
        }


class ProposedAdaptiveAEB(BaseAEBController):
    """
    Proposed Adaptive Intelligent Automatic Emergency Braking (AI-AEB):
    1. Real-time road friction adaptation: dynamically adjusts trigger thresholds
       and target deceleration based on road condition (Dry mu=0.85, Wet mu=0.50, Slippery mu=0.20).
    2. Multi-Level Collision Warning and Progressive Autonomous Braking:
       - Level 1: Forward Collision Warning (FCW) -> Visual & Audible Alerts.
       - Level 2: Stage 1 Comfort/Partial Braking -> Pre-fills brake hydraulics, cuts throttle, ~40% decel.
       - Level 3: Stage 2 Emergency Braking -> Max safe friction deceleration (100% available tyre grip).
    3. Compensates for sensor processing delay and actuator hydraulic lag.
    4. Braking latching: maintains safe controlled deceleration until standstill.
    """

    def __init__(
        self,
        ttc_fcw: float = TTC_FCW_THRESHOLD,
        ttc_stage1: float = TTC_STAGE1_BRAKE,
        ttc_stage2: float = TTC_STAGE2_BRAKE,
        safety_buffer: float = SAFETY_BUFFER_DISTANCE
    ):
        self.ttc_fcw_base = ttc_fcw
        self.ttc_stage1_base = ttc_stage1
        self.ttc_stage2_base = ttc_stage2
        self.safety_buffer = safety_buffer
        self.braking_latched = False
        self.active_latch_stage = "None"

    def evaluate(
        self,
        ego_speed: float,
        ego_y: float,
        obstacle_speed: float,
        obstacle_y: float,
        friction_coeff: float,
        sensor_delay: float,
        actuator_delay: float,
        dt: float
    ) -> Dict[str, Any]:
        kin = self.calculate_relative_kinematics(ego_speed, ego_y, obstacle_speed, obstacle_y)
        ttc = kin["ttc"]
        distance = kin["distance"]

        if ego_speed <= 0.05:
            self.braking_latched = False
            self.active_latch_stage = "None"

        # Friction-based dynamic scaling factor
        friction_factor = np.sqrt(0.85 / max(0.15, friction_coeff))
        
        # System delay compensation (seconds)
        total_sys_delay = sensor_delay + actuator_delay
        
        adaptive_fcw_ttc = (self.ttc_fcw_base * friction_factor) + total_sys_delay
        adaptive_stage1_ttc = (self.ttc_stage1_base * friction_factor) + total_sys_delay
        adaptive_stage2_ttc = (self.ttc_stage2_base * friction_factor) + total_sys_delay

        # Dynamic safe stopping distance needed right now
        max_friction_decel = friction_coeff * GRAVITY
        reaction_distance = ego_speed * total_sys_delay
        braking_distance = (ego_speed ** 2) / (2.0 * max_friction_decel) if max_friction_decel > 0 else 999.0
        required_stopping_dist = reaction_distance + braking_distance + self.safety_buffer

        # Multi-stage decision logic
        braking_active = False
        warning_level = "SAFE"
        braking_stage = "None"
        commanded_accel = 0.0

        if ego_speed > 0.05 and distance > 0:
            if distance <= required_stopping_dist * 0.85 or ttc <= adaptive_stage2_ttc or (self.braking_latched and self.active_latch_stage == "Stage 2"):
                # Stage 2: Full Emergency Autonomous Braking
                braking_active = True
                self.braking_latched = True
                self.active_latch_stage = "Stage 2"
                warning_level = "CRITICAL"
                braking_stage = "Stage 2 (Full Emergency)"
                commanded_accel = -max_friction_decel

            elif distance <= required_stopping_dist or ttc <= adaptive_stage1_ttc or (self.braking_latched and self.active_latch_stage == "Stage 1"):
                # Stage 1: Partial / Pre-Crash Comfort Braking (50% available grip)
                braking_active = True
                self.braking_latched = True
                self.active_latch_stage = "Stage 1"
                warning_level = "WARNING"
                braking_stage = "Stage 1 (Partial Pre-Braking)"
                commanded_accel = -max(3.0, max_friction_decel * 0.5)

            elif distance <= required_stopping_dist * 1.4 or ttc <= adaptive_fcw_ttc:
                # Forward Collision Warning only
                warning_level = "FCW_ALERT"
                braking_stage = "FCW (Visual/Audio Alert)"
                commanded_accel = 0.0

        # Collision risk assessment
        if distance <= 0.0:
            collision_risk = "COLLISION_OCCURRED"
        elif ttc <= adaptive_stage2_ttc or distance <= required_stopping_dist * 0.7:
            collision_risk = "HIGH_CRITICAL"
        elif ttc <= adaptive_stage1_ttc:
            collision_risk = "ELEVATED"
        elif ttc <= adaptive_fcw_ttc:
            collision_risk = "MODERATE"
        else:
            collision_risk = "LOW_SAFE"

        return {
            "strategy": "Proposed Adaptive AEB",
            "distance": round(distance, 2),
            "relative_speed": round(kin["relative_speed"], 2),
            "ttc": round(ttc, 2),
            "warning_level": warning_level,
            "braking_active": braking_active,
            "braking_stage": braking_stage,
            "commanded_accel": round(commanded_accel, 2),
            "collision_risk": collision_risk,
            "required_stopping_distance": round(required_stopping_dist, 2),
            "adaptive_stage2_ttc": round(adaptive_stage2_ttc, 2),
            "friction_scale_factor": round(friction_factor, 2)
        }
