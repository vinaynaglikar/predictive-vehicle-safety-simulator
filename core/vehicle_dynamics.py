"""
Vehicle Dynamics and Physical Motion Model
Implements longitudinal vehicle kinematics, actuator delay queues, and road friction physics.
"""

from collections import deque
from typing import Dict, Any
import numpy as np
from config.settings import (
    GRAVITY,
    ROAD_FRICTION,
    DEFAULT_SENSOR_DELAY,
    DEFAULT_ACTUATOR_DELAY
)


class VehicleDynamics:
    """
    Models the physical ego-vehicle kinematics and actuator delay dynamics.
    Longitudinal state: position (x, y), velocity v (m/s), acceleration a (m/s^2), jerk.
    """

    def __init__(
        self,
        initial_speed_kmh: float = 60.0,
        road_condition: str = "Dry",
        sensor_delay: float = DEFAULT_SENSOR_DELAY,
        actuator_delay: float = DEFAULT_ACTUATOR_DELAY,
        dt: float = 0.05
    ):
        self.dt = dt
        self.x = 0.0  # Lateral position (lane center = 0.0, left = -3.6, right = +3.6)
        self.y = 0.0  # Longitudinal road distance (m)
        self.target_lane_x = 0.0
        self.lateral_speed = 0.0  # m/s

        # Speed and acceleration
        self.speed = initial_speed_kmh / 3.6  # m/s
        self.initial_speed = self.speed
        self.acceleration = 0.0  # m/s^2 (positive = accelerating, negative = braking)
        self.target_acceleration = 0.0

        # Road friction
        self.road_condition = road_condition
        self.friction_coeff = ROAD_FRICTION.get(road_condition, 0.85)

        # Actuator and sensor delay queues (FIFO buffers)
        self.sensor_delay = sensor_delay
        self.actuator_delay = actuator_delay
        
        sensor_queue_len = max(1, int(round(sensor_delay / dt)))
        actuator_queue_len = max(1, int(round(actuator_delay / dt)))
        
        self.sensor_delay_buffer = deque(maxlen=sensor_queue_len)
        self.actuator_delay_buffer = deque(maxlen=actuator_queue_len)

        # Vehicle physical parameters
        self.mass = 1600.0  # kg (Mid-size modern electric vehicle)
        self.length = 4.6   # m
        self.width = 1.9    # m
        self.max_engine_accel = 3.0  # m/s^2
        self.wheelbase = 2.8 # m

        # State flags
        self.is_stopped = False
        self.steering_angle = 0.0  # degrees

    def set_road_condition(self, condition: str):
        """Update road surface friction condition."""
        self.road_condition = condition
        self.friction_coeff = ROAD_FRICTION.get(condition, 0.85)

    def get_max_braking_deceleration(self) -> float:
        """Maximum achievable deceleration based on tyre-road friction."""
        return self.friction_coeff * GRAVITY

    def calculate_theoretical_stopping_distance(
        self,
        current_speed: float,
        system_delay: float,
        braking_decel: float
    ) -> Dict[str, float]:
        """
        Calculates theoretical stopping distance components:
        d_reaction = v * system_delay
        d_braking  = v^2 / (2 * braking_decel)
        d_total    = d_reaction + d_braking
        """
        eff_decel = max(0.5, min(braking_decel, self.get_max_braking_deceleration()))
        d_reaction = current_speed * system_delay
        d_braking = (current_speed ** 2) / (2.0 * eff_decel)
        d_total = d_reaction + d_braking
        braking_time = system_delay + (current_speed / eff_decel)
        
        return {
            "reaction_distance": d_reaction,
            "braking_distance": d_braking,
            "total_stopping_distance": d_total,
            "estimated_braking_time": braking_time,
            "effective_deceleration": eff_decel
        }

    def command_acceleration(self, requested_accel: float):
        """Push requested acceleration into actuator delay buffer."""
        # Clamp to physical friction limits
        max_decel = -self.get_max_braking_deceleration()
        clamped_accel = np.clip(requested_accel, max_decel, self.max_engine_accel)
        self.actuator_delay_buffer.append(float(clamped_accel))

    def step(self, steering_command: float = 0.0):
        """
        Advance vehicle dynamics by dt seconds.
        Accounts for actuator delay, longitudinal kinematics, and lateral lane transitions.
        """
        # Retrieve delayed actuation (or current target if buffer not full)
        if len(self.actuator_delay_buffer) > 0:
            effective_accel = self.actuator_delay_buffer[0]
        else:
            effective_accel = self.target_acceleration

        # Apply deceleration or acceleration with rate limiting (jerk smoothing)
        max_jerk = 25.0  # m/s^3 (hydraulic brake pressure build rate)
        max_delta_a = max_jerk * self.dt
        delta_a = effective_accel - self.acceleration
        delta_a = np.clip(delta_a, -max_delta_a, max_delta_a)
        self.acceleration += delta_a

        # Update longitudinal speed
        self.speed += self.acceleration * self.dt
        if self.speed <= 0.01:
            self.speed = 0.0
            self.acceleration = 0.0
            self.is_stopped = True
        else:
            self.is_stopped = False

        # Update longitudinal position
        self.y += self.speed * self.dt

        # Lateral movement / Lane keeping / Lane change
        self.steering_angle = steering_command
        # Lateral velocity response proportional to steering angle
        lateral_rate = np.clip(steering_command * 1.5, -2.5, 2.5)  # m/s
        self.x += lateral_rate * self.dt
        
        # Clamp x to road boundaries (-5.4m to +5.4m for 3-lane road)
        self.x = float(np.clip(self.x, -5.4, 5.4))

    def get_state(self) -> Dict[str, Any]:
        """Returns instantaneous physical state."""
        return {
            "x": round(self.x, 3),
            "y": round(self.y, 3),
            "speed_ms": round(self.speed, 3),
            "speed_kmh": round(self.speed * 3.6, 2),
            "acceleration": round(self.acceleration, 3),
            "deceleration_g": round(-self.acceleration / GRAVITY, 3) if self.acceleration < 0 else 0.0,
            "road_condition": self.road_condition,
            "friction_coeff": round(self.friction_coeff, 3),
            "is_stopped": self.is_stopped,
            "steering_angle": round(self.steering_angle, 2)
        }
