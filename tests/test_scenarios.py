"""
Automated Test Suite for Scenarios 1 to 11
Executes all required engineering project scenarios and generates verifiable test reports.
"""

import os
import sys
import unittest
import pandas as pd

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.safety_engine import SafetyEngine
from config.settings import ROAD_FRICTION


class TestVehicleSafetyScenarios(unittest.TestCase):
    """
    Executes and validates Scenarios 1 through 11:
    Scenario 1: Stationary obstacle ahead
    Scenario 2: Moving vehicle ahead
    Scenario 3: Emergency braking on dry road
    Scenario 4: Emergency braking on wet road
    Scenario 5: Emergency braking on slippery road
    Scenario 6: Left blind-spot approach
    Scenario 7: Right blind-spot approach
    Scenario 8: Unsafe lane-change attempt & steering intervention
    Scenario 9: Simulated vehicle collision
    Scenario 10: Accident detection & SOS alert generation
    Scenario 11: Combined driving scenario involving all 3 modules
    """

    @classmethod
    def setUpClass(cls):
        os.makedirs("reports", exist_ok=True)
        os.makedirs("data", exist_ok=True)
        cls.results = []

    def run_simulation_to_completion(self, engine: SafetyEngine, max_seconds: float = 6.0) -> dict:
        """Runs the simulation engine until ego vehicle stops or max_seconds elapse."""
        max_steps = int(max_seconds / engine.dt)
        for _ in range(max_steps):
            snapshot = engine.step()
            if engine.ego.is_stopped or snapshot["accident"]["accident_confirmed"]:
                break
        return snapshot

    def test_scenario_1_stationary_obstacle(self):
        """Scenario 1: Stationary obstacle ahead (60 km/h, 50m dist, Dry road)."""
        engine = SafetyEngine(initial_speed_kmh=60.0, front_obstacle_dist=50.0, obstacle_type="Stationary", road_condition="Dry")
        final = self.run_simulation_to_completion(engine)
        ego = final["ego_state"]
        obs = final["obstacle"]

        self.assertTrue(ego["is_stopped"], "Vehicle must come to a complete stop.")
        self.assertGreater(obs["distance"], 0.5, "Vehicle must stop safely before colliding.")

        self.results.append({
            "Scenario": "Scenario 1: Stationary Obstacle",
            "Initial Speed (km/h)": 60.0,
            "Obstacle Type": "Stationary",
            "Road Condition": "Dry",
            "Stopping Distance (m)": round(50.0 - obs["distance"], 2),
            "Final Margin (m)": obs["distance"],
            "Outcome": "SAFE STOP VERIFIED"
        })

    def test_scenario_2_moving_vehicle_ahead(self):
        """Scenario 2: Moving vehicle ahead (80 km/h closing in on 35 km/h car)."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=45.0, obstacle_type="Moving", obstacle_speed_kmh=35.0, road_condition="Dry")
        final = self.run_simulation_to_completion(engine, max_seconds=7.0)
        obs = final["obstacle"]
        aeb = final["active_aeb"]

        self.assertGreater(obs["distance"], 0.5, "Safe distance maintained behind moving vehicle.")
        self.results.append({
            "Scenario": "Scenario 2: Moving Vehicle Ahead",
            "Initial Speed (km/h)": 80.0,
            "Obstacle Type": "Moving (35 km/h)",
            "Road Condition": "Dry",
            "Stopping Distance (m)": round(45.0 - obs["distance"], 2),
            "Final Margin (m)": obs["distance"],
            "Outcome": "ADAPTIVE BRAKING ENGAGED / SAFE MARGIN"
        })

    def test_scenario_3_dry_road_braking(self):
        """Scenario 3: Emergency braking on dry road (mu = 0.85)."""
        engine = SafetyEngine(initial_speed_kmh=90.0, front_obstacle_dist=50.0, road_condition="Dry")
        final = self.run_simulation_to_completion(engine)
        self.assertTrue(final["ego_state"]["is_stopped"])
        self.assertGreater(final["obstacle"]["distance"], 0.5)

        self.results.append({
            "Scenario": "Scenario 3: Dry Road Emergency Braking",
            "Initial Speed (km/h)": 90.0,
            "Obstacle Type": "Stationary",
            "Road Condition": "Dry (mu=0.85)",
            "Stopping Distance (m)": round(50.0 - final["obstacle"]["distance"], 2),
            "Final Margin (m)": final["obstacle"]["distance"],
            "Outcome": "SAFE STOP VERIFIED"
        })

    def test_scenario_4_wet_road_braking(self):
        """Scenario 4: Emergency braking on wet road (mu = 0.50)."""
        engine = SafetyEngine(initial_speed_kmh=70.0, front_obstacle_dist=50.0, road_condition="Wet")
        final = self.run_simulation_to_completion(engine)
        self.assertTrue(final["ego_state"]["is_stopped"])
        self.assertGreater(final["obstacle"]["distance"], 0.5)

        self.results.append({
            "Scenario": "Scenario 4: Wet Road Emergency Braking",
            "Initial Speed (km/h)": 70.0,
            "Obstacle Type": "Stationary",
            "Road Condition": "Wet (mu=0.50)",
            "Stopping Distance (m)": round(50.0 - final["obstacle"]["distance"], 2),
            "Final Margin (m)": final["obstacle"]["distance"],
            "Outcome": "ADAPTIVE EXTENDED BRAKING / SAFE STOP"
        })

    def test_scenario_5_slippery_road_braking(self):
        """Scenario 5: Emergency braking on slippery/icy road (mu = 0.20)."""
        engine = SafetyEngine(initial_speed_kmh=50.0, front_obstacle_dist=60.0, road_condition="Slippery")
        final = self.run_simulation_to_completion(engine, max_seconds=8.0)
        self.assertTrue(final["ego_state"]["is_stopped"])
        self.assertGreater(final["obstacle"]["distance"], 0.5)

        self.results.append({
            "Scenario": "Scenario 5: Slippery Road Braking",
            "Initial Speed (km/h)": 50.0,
            "Obstacle Type": "Stationary",
            "Road Condition": "Slippery (mu=0.20)",
            "Stopping Distance (m)": round(60.0 - final["obstacle"]["distance"], 2),
            "Final Margin (m)": final["obstacle"]["distance"],
            "Outcome": "LOW-FRICTION ADAPTIVE SAFE STOP"
        })

    def test_scenario_6_left_blind_spot(self):
        """Scenario 6: Vehicle approaching from left blind spot."""
        engine = SafetyEngine(initial_speed_kmh=60.0, front_obstacle_dist=80.0)
        engine.surrounding_vehicles = [{
            "id": "LEFT_CAR", "lane": "LEFT", "x": -3.6, "y": -2.0, "speed": 18.0
        }]
        snapshot = engine.step()
        bsd = snapshot["blind_spot"]

        self.assertEqual(bsd["left_blind_spot"], "HAZARD DETECTED")
        self.assertTrue(bsd["left_vehicle_present"])

        self.results.append({
            "Scenario": "Scenario 6: Left Blind-Spot Approaching",
            "Initial Speed (km/h)": 60.0,
            "Obstacle Type": "Adjacent Vehicle",
            "Road Condition": "Dry",
            "Stopping Distance (m)": "N/A (Monitoring)",
            "Final Margin (m)": bsd["min_left_distance"],
            "Outcome": "LEFT BLIND-SPOT HAZARD DETECTED"
        })

    def test_scenario_7_right_blind_spot(self):
        """Scenario 7: Vehicle approaching from right blind spot."""
        engine = SafetyEngine(initial_speed_kmh=60.0, front_obstacle_dist=80.0)
        engine.surrounding_vehicles = [{
            "id": "RIGHT_CAR", "lane": "RIGHT", "x": 3.6, "y": -1.5, "speed": 19.0
        }]
        snapshot = engine.step()
        bsd = snapshot["blind_spot"]

        self.assertEqual(bsd["right_blind_spot"], "HAZARD DETECTED")
        self.assertTrue(bsd["right_vehicle_present"])

        self.results.append({
            "Scenario": "Scenario 7: Right Blind-Spot Hazard",
            "Initial Speed (km/h)": 60.0,
            "Obstacle Type": "Adjacent Vehicle",
            "Road Condition": "Dry",
            "Stopping Distance (m)": "N/A (Monitoring)",
            "Final Margin (m)": bsd["min_right_distance"],
            "Outcome": "RIGHT BLIND-SPOT HAZARD DETECTED"
        })

    def test_scenario_8_unsafe_lane_change_intervention(self):
        """Scenario 8: Unsafe lane-change attempt & steering intervention."""
        engine = SafetyEngine(initial_speed_kmh=60.0, front_obstacle_dist=80.0)
        engine.surrounding_vehicles = [{
            "id": "LEFT_CAR", "lane": "LEFT", "x": -3.6, "y": -2.0, "speed": 18.0
        }]
        engine.driver_lane_intent = "LEFT"
        engine.enable_steering_intervention = True

        snapshot = engine.step()
        bsd = snapshot["blind_spot"]

        self.assertTrue(bsd["unsafe_lane_change"], "Lane change must be marked unsafe.")
        self.assertTrue(bsd["steering_intervention_active"], "Steering intervention must trigger.")

        self.results.append({
            "Scenario": "Scenario 8: Unsafe Lane Change Intervention",
            "Initial Speed (km/h)": 60.0,
            "Obstacle Type": "Adjacent Vehicle",
            "Road Condition": "Dry",
            "Stopping Distance (m)": "N/A (Lateral Assist)",
            "Final Margin (m)": bsd["min_left_distance"],
            "Outcome": "STEERING INTERVENTION PREVENTED COLLISION"
        })

    def test_scenario_9_simulated_collision(self):
        """Scenario 9: High-speed collision impact."""
        engine = SafetyEngine(initial_speed_kmh=100.0, front_obstacle_dist=5.0)
        engine.aeb_strategy = "Conventional Driver Braking"  # Delayed driver triggers crash
        final = self.run_simulation_to_completion(engine, max_seconds=1.5)
        accident = final["accident"]

        self.assertTrue(accident["accident_confirmed"], "Impact must be confirmed.")
        self.results.append({
            "Scenario": "Scenario 9: Simulated Vehicle Collision",
            "Initial Speed (km/h)": 100.0,
            "Obstacle Type": "Stationary Wall",
            "Road Condition": "Dry",
            "Stopping Distance (m)": "Collided",
            "Final Margin (m)": 0.0,
            "Outcome": f"CRASH CONFIRMED (Delta-V: {accident['delta_v_kmh']} km/h)"
        })

    def test_scenario_10_accident_detection_and_sos(self):
        """Scenario 10: Accident detection and emergency alert generation."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=10.0)
        engine.manual_crash_trigger = True
        snapshot = engine.step()
        accident = snapshot["accident"]
        alert = snapshot["emergency_alert"]

        self.assertTrue(accident["accident_confirmed"])
        self.assertTrue(alert["alert_generated"])
        self.assertEqual(alert["dispatch_status"], "DELIVERED_TO_EMS")

        self.results.append({
            "Scenario": "Scenario 10: Crash Sensing & Emergency SOS",
            "Initial Speed (km/h)": 80.0,
            "Obstacle Type": "Crash Injection",
            "Road Condition": "Dry",
            "Stopping Distance (m)": "Impact Event",
            "Final Margin (m)": 0.0,
            "Outcome": "AUTOMATIC eCALL DISPATCHED TO EMS"
        })

    def test_scenario_11_combined_safety_scenario(self):
        """Scenario 11: Combined driving scenario involving all three modules."""
        # 75 km/h on wet road (mu=0.50) requires ~49m stopping distance. Set 56m to allow safe stop.
        engine = SafetyEngine(initial_speed_kmh=75.0, front_obstacle_dist=56.0, road_condition="Wet")
        engine.surrounding_vehicles = [{
            "id": "LEFT_CAR", "lane": "LEFT", "x": -3.6, "y": -2.0, "speed": 22.0
        }]
        engine.driver_lane_intent = "LEFT"
        engine.enable_steering_intervention = True

        # Check initial lane change intervention
        first_step = engine.step()
        bsd_initial = first_step["blind_spot"]
        self.assertTrue(bsd_initial["unsafe_lane_change"], "Unsafe lane change must be flagged initially.")
        self.assertTrue(bsd_initial["steering_intervention_active"], "Steering intervention must be active.")

        # Complete longitudinal simulation
        final = self.run_simulation_to_completion(engine, max_seconds=8.0)
        ego = final["ego_state"]

        self.assertTrue(ego["is_stopped"], "Vehicle must stop safely.")
        self.assertGreater(final["obstacle"]["distance"], 0.5, "Safe margin must remain before obstacle.")

        self.results.append({
            "Scenario": "Scenario 11: Combined Full-Safety Module Loop",
            "Initial Speed (km/h)": 75.0,
            "Obstacle Type": "Stationary & Blind-Spot Hazard",
            "Road Condition": "Wet (mu=0.50)",
            "Stopping Distance (m)": round(56.0 - final["obstacle"]["distance"], 2),
            "Final Margin (m)": final["obstacle"]["distance"],
            "Outcome": "AEB SAFE STOP & BSD STEERING INTERVENTION SUCCESS"
        })

    @classmethod
    def tearDownClass(cls):
        df = pd.DataFrame(cls.results)
        df.to_csv("reports/scenario_test_results.csv", index=False)
        print("\n=== SCENARIO TEST EXECUTION COMPLETE ===")
        print(df.to_string(index=False))


if __name__ == "__main__":
    unittest.main()
