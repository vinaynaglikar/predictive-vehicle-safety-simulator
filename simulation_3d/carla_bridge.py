"""
CARLA Simulator Integration Bridge
Connects the common Python Safety Engine to a live CARLA Simulator server (v0.9.13+).
Gracefully detects if CARLA server is unavailable and triggers the fallback 3D engine.
"""

from typing import Dict, Any, Optional
import time
import logging

logger = logging.getLogger(__name__)

# Attempt CARLA import
CARLA_AVAILABLE = False
try:
    import carla
    CARLA_AVAILABLE = True
except ImportError:
    CARLA_AVAILABLE = False


class CarlaBridge:
    """
    Manages client connection, world actors, and sensor synchronization with CARLA Simulator.
    """

    def __init__(self, host: str = "localhost", port: int = 2000, timeout: float = 3.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.client = None
        self.world = None
        self.ego_vehicle = None
        self.front_obstacle = None
        self.connected = False
        self.status_message = "CARLA client initialized (Standby)"

    def connect(self) -> bool:
        """Attempts to connect to a running CARLA server on host:port."""
        if not CARLA_AVAILABLE:
            self.connected = False
            self.status_message = "CARLA Python API ('carla' wheel) not installed in Python environment."
            return False

        try:
            self.client = carla.Client(self.host, self.port)
            self.client.set_timeout(self.timeout)
            self.world = self.client.get_world()
            self.connected = True
            self.status_message = f"Connected successfully to CARLA Server at {self.host}:{self.port}."
            return True
        except Exception as e:
            self.connected = False
            self.status_message = f"CARLA Server unreachable at {self.host}:{self.port} ({str(e)}). Using 3D Fallback."
            return False

    def sync_safety_engine(self, engine_state: Dict[str, Any]):
        """
        Transfers steering and brake commands calculated by SafetyEngine into CARLA vehicle physics.
        """
        if not self.connected or self.ego_vehicle is None:
            return

        active_aeb = engine_state.get("active_aeb", {})
        commanded_accel = active_aeb.get("commanded_accel", 0.0)
        steering_torque = engine_state.get("blind_spot", {}).get("steering_override_torque", 0.0)

        # Map to CARLA VehicleControl
        control = carla.VehicleControl()
        if commanded_accel < 0:
            # Brake active: normalize deceleration
            control.throttle = 0.0
            control.brake = min(1.0, abs(commanded_accel) / 8.5)
        else:
            control.throttle = 0.3
            control.brake = 0.0

        control.steer = float(steering_torque)
        self.ego_vehicle.apply_control(control)

    def get_carla_state(self) -> Dict[str, Any]:
        """Reads physical telemetry from CARLA ego vehicle actor."""
        if not self.connected or self.ego_vehicle is None:
            return {"connected": False, "status": self.status_message}

        transform = self.ego_vehicle.get_transform()
        vel = self.ego_vehicle.get_velocity()
        speed_ms = (vel.x**2 + vel.y**2 + vel.z**2)**0.5

        return {
            "connected": True,
            "status": "ONLINE",
            "location": {"x": transform.location.x, "y": transform.location.y, "z": transform.location.z},
            "speed_kmh": speed_ms * 3.6,
            "heading": transform.rotation.yaw
        }
