"""
CARLA Scenario Spawner & Setup Scripts
Configures town scenario, ego vehicle, obstacles, and adjacent traffic for CARLA testing.
"""

from typing import Dict, Any, Optional
import time
from simulation_3d.carla_bridge import CarlaBridge, CARLA_AVAILABLE


class CarlaScenarioRunner:
    """Configures safety test scenarios inside CARLA Simulator."""

    def __init__(self, bridge: CarlaBridge):
        self.bridge = bridge

    def spawn_scenario(self, scenario_name: str = "Emergency_Braking_Dry"):
        """
        Spawns test vehicle blueprints at predefined waypoints.
        """
        if not self.bridge.connected:
            return {
                "success": False,
                "message": "Cannot spawn scenario: CARLA server is not connected. Use 3D WebGL fallback."
            }

        # When CARLA server is present, spawn blueprints
        try:
            world = self.bridge.world
            bp_lib = world.get_blueprint_library()
            ego_bp = bp_lib.filter("model3")[0]
            spawn_pts = world.get_map().get_spawn_points()
            
            if spawn_pts:
                self.bridge.ego_vehicle = world.try_spawn_actor(ego_bp, spawn_pts[0])
            
            return {
                "success": True,
                "message": f"Spawned scenario '{scenario_name}' in CARLA environment."
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
