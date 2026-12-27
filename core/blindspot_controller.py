"""
Blind-Spot Accident Prevention System (BSAPS)
Implements ISO 17387 compliant Blind Spot Detection (BSD) and Lane Change Assist (LCA):
- Left and right blind-spot zone coverage.
- Approaching vehicle relative speed & distance tracking.
- Unsafe lane-change detection and collision risk estimation.
- Simulated active steering intervention to prevent lane deviations into occupied space.
"""

from typing import Dict, Any, List, Optional
import numpy as np
from config.settings import (
    BSD_ZONE_X_MIN,
    BSD_ZONE_X_MAX,
    BSD_ZONE_Y_MIN,
    BSD_ZONE_Y_MAX,
    BSD_TTC_THRESHOLD,
    BSD_WARNING_DISTANCE,
    LANE_WIDTH
)


class BlindSpotController:
    """
    Monitors adjacent left and right traffic lanes.
    Detects rear-approaching vehicles and blind-spot occupancy.
    Prevents accidents when driver attempts unsafe lane change.
    """

    def __init__(
        self,
        ttc_threshold: float = BSD_TTC_THRESHOLD,
        warning_distance: float = BSD_WARNING_DISTANCE,
        lane_width: float = LANE_WIDTH
    ):
        self.ttc_threshold = ttc_threshold
        self.warning_distance = warning_distance
        self.lane_width = lane_width
        
        # Steering intervention state
        self.intervention_active = False
        self.intervention_torque = 0.0  # Normalized opposing correction (-1.0 to 1.0)
        self.intervention_counter = 0

    def evaluate(
        self,
        ego_speed: float,
        ego_x: float,
        ego_y: float,
        driver_lane_change_intent: str,  # 'NONE', 'LEFT', 'RIGHT'
        surrounding_vehicles: List[Dict[str, Any]],
        enable_steering_intervention: bool = True
    ) -> Dict[str, Any]:
        """
        Evaluate blind-spot presence, closing vehicles, and lane change safety.
        driver_lane_change_intent: 'LEFT', 'RIGHT', or 'NONE'
        surrounding_vehicles: list of dicts with:
            {'id': str, 'lane': 'LEFT'/'RIGHT'/'FRONT', 'x': float, 'y': float, 'speed': float}
        """
        left_detected = False
        right_detected = False
        left_approaching = False
        right_approaching = False
        
        min_left_ttc = 999.0
        min_right_ttc = 999.0
        min_left_dist = 999.0
        min_right_dist = 999.0
        
        left_hazard_vehicle = None
        right_hazard_vehicle = None

        for vehicle in surrounding_vehicles:
            vx = vehicle["x"]
            vy = vehicle["y"]
            v_speed = vehicle["speed"]

            rel_x = vx - ego_x
            rel_y = vy - ego_y
            rel_speed = v_speed - ego_speed  # Positive if other vehicle is faster (approaching from rear)

            # Left lane checks (-4.5m <= rel_x <= -1.5m)
            if -4.5 <= rel_x <= -1.5:
                # Blind spot spatial zone check (alongside or just behind)
                if BSD_ZONE_Y_MIN <= rel_y <= BSD_ZONE_Y_MAX:
                    left_detected = True
                    min_left_dist = min(min_left_dist, abs(rel_y))
                    left_hazard_vehicle = vehicle
                
                # Approaching from rear in left lane
                if rel_y < 0 and abs(rel_y) <= self.warning_distance:
                    if rel_speed > 0.5:  # Closing in
                        ttc_rear = abs(rel_y) / rel_speed
                        min_left_ttc = min(min_left_ttc, ttc_rear)
                        if ttc_rear <= self.ttc_threshold:
                            left_approaching = True
                            left_hazard_vehicle = vehicle
                    min_left_dist = min(min_left_dist, abs(rel_y))

            # Right lane checks (+1.5m <= rel_x <= +4.5m)
            elif 1.5 <= rel_x <= 4.5:
                # Blind spot spatial zone check
                if BSD_ZONE_Y_MIN <= rel_y <= BSD_ZONE_Y_MAX:
                    right_detected = True
                    min_right_dist = min(min_right_dist, abs(rel_y))
                    right_hazard_vehicle = vehicle
                
                # Approaching from rear in right lane
                if rel_y < 0 and abs(rel_y) <= self.warning_distance:
                    if rel_speed > 0.5:  # Closing in
                        ttc_rear = abs(rel_y) / rel_speed
                        min_right_ttc = min(min_right_ttc, ttc_rear)
                        if ttc_rear <= self.ttc_threshold:
                            right_approaching = True
                            right_hazard_vehicle = vehicle
                    min_right_dist = min(min_right_dist, abs(rel_y))

        # Independent blocked-lane reasons for explainable Driving Decision output
        left_blocked = left_detected or left_approaching
        right_blocked = right_detected or right_approaching
        both_occupied = left_blocked and right_blocked

        left_reason = None
        if left_approaching:
            left_reason = "Left lane change blocked: vehicle approaching from behind"
        elif left_detected:
            left_reason = "Left lane change blocked: vehicle in left blind spot"

        right_reason = None
        if right_approaching:
            right_reason = "Right lane change blocked: vehicle approaching from behind"
        elif right_detected:
            right_reason = "Right lane change blocked: vehicle in right blind spot"

        prohibited_lanes = []
        if left_blocked:
            prohibited_lanes.append("LEFT")
        if right_blocked:
            prohibited_lanes.append("RIGHT")

        # Lane Change Collision Risk & Warning Logic
        unsafe_lane_change = False
        warning_msg = "CLEAR"
        warning_level = "SAFE"
        steering_override = 0.0

        if both_occupied and driver_lane_change_intent in ("LEFT", "RIGHT"):
            unsafe_lane_change = True
            warning_level = "CRITICAL_WARNING"
            warning_msg = "Left and right lane changes blocked: both blind spots occupied; holding ego lane"
            # Do not steer toward either occupied adjacent lane
            self.intervention_active = False
            steering_override = 0.0
        elif driver_lane_change_intent == "LEFT":
            if left_blocked:
                unsafe_lane_change = True
                warning_level = "CRITICAL_WARNING"
                warning_msg = left_reason or "ABORT LANE CHANGE: Hazard in Left Blind Spot!"
                if enable_steering_intervention:
                    self.intervention_active = True
                    # Steer gently back toward right / center lane (unless right is also occupied)
                    steering_override = 0.0 if right_blocked else 0.6
            else:
                warning_msg = "LEFT LANE CLEAR - SAFE TO CHANGE"
                warning_level = "SAFE"
                self.intervention_active = False

        elif driver_lane_change_intent == "RIGHT":
            if right_blocked:
                unsafe_lane_change = True
                warning_level = "CRITICAL_WARNING"
                warning_msg = right_reason or "ABORT LANE CHANGE: Hazard in Right Blind Spot!"
                if enable_steering_intervention:
                    self.intervention_active = True
                    # Steer gently back toward left / center lane (unless left is also occupied)
                    steering_override = 0.0 if left_blocked else -0.6
            else:
                warning_msg = "RIGHT LANE CLEAR - SAFE TO CHANGE"
                warning_level = "SAFE"
                self.intervention_active = False
        else:
            self.intervention_active = False

        # Status text for displays
        left_status = "HAZARD DETECTED" if left_blocked else "CLEAR"
        right_status = "HAZARD DETECTED" if right_blocked else "CLEAR"

        return {
            "left_blind_spot": left_status,
            "right_blind_spot": right_status,
            "left_vehicle_present": left_detected,
            "right_vehicle_present": right_detected,
            "left_rear_approaching": left_approaching,
            "right_rear_approaching": right_approaching,
            "both_occupied": both_occupied,
            "prohibited_lanes": prohibited_lanes,
            "left_block_reason": left_reason,
            "right_block_reason": right_reason,
            "min_left_ttc": round(min_left_ttc, 2) if min_left_ttc < 100 else 999.0,
            "min_right_ttc": round(min_right_ttc, 2) if min_right_ttc < 100 else 999.0,
            "min_left_distance": round(min_left_dist, 2) if min_left_dist < 100 else 999.0,
            "min_right_distance": round(min_right_dist, 2) if min_right_dist < 100 else 999.0,
            "driver_intent": driver_lane_change_intent,
            "unsafe_lane_change": unsafe_lane_change,
            "warning_message": warning_msg,
            "warning_level": warning_level,
            "steering_intervention_active": self.intervention_active,
            "steering_override_torque": steering_override,
            "left_hazard": left_hazard_vehicle,
            "right_hazard": right_hazard_vehicle
        }
