"""
Automatic Accident Detection and Crash Sensing
Implements multi-sensor crash verification and false-trigger rejection:
- Sudden deceleration monitoring (>g impact thresholds).
- Delta-V velocity collapse verification.
- Rolling black-box recording buffer.
- Impact severity grading (Low, Moderate, Severe, Critical).
"""

from collections import deque
from datetime import datetime, timezone
from typing import Dict, Any, List
import numpy as np
from config.settings import (
    GRAVITY,
    CRASH_DECEL_THRESHOLD_G,
    CRASH_CONFIRMATION_WINDOW,
    CRASH_DELTA_V_THRESHOLD
)


class AccidentDetector:
    """
    Detects real physical impact collisions while filtering out false positives
    (such as hard AEB braking, potholes, or speed bumps).
    State progression: NORMAL -> SUSPECTED_IMPACT -> CONFIRMED_ACCIDENT
    """

    def __init__(
        self,
        decel_threshold_g: float = CRASH_DECEL_THRESHOLD_G,
        confirmation_window_s: float = CRASH_CONFIRMATION_WINDOW,
        delta_v_threshold_ms: float = CRASH_DELTA_V_THRESHOLD,
        dt: float = 0.05
    ):
        self.decel_threshold_g = decel_threshold_g
        self.confirmation_window = confirmation_window_s
        self.delta_v_threshold = delta_v_threshold_ms
        self.dt = dt

        # State machine
        self.status = "NORMAL"  # "NORMAL", "SUSPECTED_IMPACT", "CONFIRMED_ACCIDENT"
        self.accident_confirmed = False
        self.false_positive_rejected = False
        
        # Crash metrics
        self.suspected_timer = 0.0
        self.impact_speed = 0.0
        self.post_impact_speed = 0.0
        self.peak_decel_g = 0.0
        self.delta_v = 0.0
        self.severity = "NONE"
        self.timestamp = ""
        self.confirmation_time_ms = 0.0

        # Rolling black-box buffer (5.0 seconds at 20 Hz = 100 entries)
        self.blackbox_buffer = deque(maxlen=100)

    def evaluate(
        self,
        current_speed: float,
        acceleration: float,
        distance_to_obstacle: float,
        simulated_crash_trigger: bool = False,
        road_friction: float = 0.85
    ) -> Dict[str, Any]:
        """
        Evaluate sensor inputs every time step.
        acceleration in m/s^2 (negative for deceleration).
        """
        decel_g = (-acceleration / GRAVITY) if acceleration < 0 else 0.0
        
        # Save telemetry to rolling black-box buffer
        self.blackbox_buffer.append({
            "speed": current_speed,
            "acceleration": acceleration,
            "decel_g": decel_g,
            "distance": distance_to_obstacle,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        if not self.accident_confirmed:
            # 1. Physics collision check: distance <= 0 with closing speed > 2 m/s OR manual crash injection
            physical_impact = (distance_to_obstacle <= 0.0 and current_speed > 1.5) or simulated_crash_trigger

            # 2. Impact deceleration spike detection
            # Note: normal friction-limited braking decel cannot exceed friction * 1.0g (e.g. 0.85g on dry road).
            # An impact produces deceleration spikes of 3.8g to 20g+.
            g_spike = decel_g >= self.decel_threshold_g

            if physical_impact or g_spike:
                if self.status == "NORMAL":
                    self.status = "SUSPECTED_IMPACT"
                    self.impact_speed = current_speed
                    self.suspected_timer = 0.0
                    self.peak_decel_g = max(decel_g, 4.2 if simulated_crash_trigger else decel_g)

            if self.status == "SUSPECTED_IMPACT":
                self.suspected_timer += self.dt
                self.peak_decel_g = max(self.peak_decel_g, decel_g)

                # Confirmation Window: wait up to confirmation_window to verify Delta-V collapse
                if self.suspected_timer >= self.confirmation_window or physical_impact:
                    # Calculate velocity drop over window
                    self.post_impact_speed = current_speed
                    self.delta_v = max(self.impact_speed - self.post_impact_speed, 6.0 if simulated_crash_trigger else 0.0)

                    # Multi-sensor Fusion Confirmation Rule:
                    # An accident is confirmed if Delta-V >= threshold AND (peak decel >= threshold OR physical contact)
                    if (self.delta_v >= self.delta_v_threshold or physical_impact) and (self.peak_decel_g >= self.decel_threshold_g or physical_impact):
                        self.accident_confirmed = True
                        self.status = "CONFIRMED_ACCIDENT"
                        self.timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                        self.confirmation_time_ms = round(self.suspected_timer * 1000, 1)
                        self.severity = self._classify_severity(self.delta_v, self.peak_decel_g)
                    else:
                        # Rejection of false alarm (e.g. transient pothole spike or harsh braking)
                        self.status = "NORMAL"
                        self.false_positive_rejected = True
                        self.suspected_timer = 0.0

        return {
            "status": self.status,
            "accident_confirmed": self.accident_confirmed,
            "peak_decel_g": round(self.peak_decel_g, 2),
            "current_decel_g": round(decel_g, 2),
            "delta_v_ms": round(self.delta_v, 2),
            "delta_v_kmh": round(self.delta_v * 3.6, 2),
            "severity": self.severity,
            "timestamp": self.timestamp,
            "confirmation_time_ms": self.confirmation_time_ms,
            "false_positive_rejected": self.false_positive_rejected
        }

    @staticmethod
    def _classify_severity(delta_v: float, peak_g: float) -> str:
        """
        Classifies collision severity based on Delta-V (m/s) and peak G-forces:
        - Low: Delta-V < 4.2 m/s (15 km/h)
        - Moderate: 4.2 <= Delta-V < 9.7 m/s (15 - 35 km/h)
        - Severe: 9.7 <= Delta-V < 15.3 m/s (35 - 55 km/h)
        - Critical: Delta-V >= 15.3 m/s (55+ km/h) or peak G >= 12g
        """
        delta_v_kmh = delta_v * 3.6
        if delta_v_kmh >= 55.0 or peak_g >= 12.0:
            return "CRITICAL / FATAL RISK"
        elif delta_v_kmh >= 35.0 or peak_g >= 7.0:
            return "SEVERE IMPACT"
        elif delta_v_kmh >= 15.0 or peak_g >= 4.0:
            return "MODERATE COLLISION"
        else:
            return "MINOR IMPACT"

    def reset(self):
        """Reset accident detector state."""
        self.status = "NORMAL"
        self.accident_confirmed = False
        self.false_positive_rejected = False
        self.suspected_timer = 0.0
        self.impact_speed = 0.0
        self.post_impact_speed = 0.0
        self.peak_decel_g = 0.0
        self.delta_v = 0.0
        self.severity = "NONE"
        self.timestamp = ""
        self.confirmation_time_ms = 0.0
        self.blackbox_buffer.clear()
