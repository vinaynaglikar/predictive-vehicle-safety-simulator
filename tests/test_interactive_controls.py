"""
Interactive Functional Validation for ADAS Controls & Telemetry
Tests all 9 operational requirements:
TEST 1: Start advances clock and moves vehicles.
TEST 2: Pause stops simulation updates and freezes movement.
TEST 3: Resume continues simulation from paused state.
TEST 4: Reset restores initial parameters and clears history.
TEST 5: Left blind spot + left lane change produces warning.
TEST 6: Right blind spot + right lane change triggers intervention.
TEST 7: Front obstacle triggers AEB risk assessment and autonomous braking.
TEST 8: Collision injection triggers accident detector and emergency SOS.
TEST 9: Telemetry history populates all 5 charts.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.safety_engine import SafetyEngine
from dashboard.charts import create_bottom_panel_charts, calculate_strategy_comparison_table


class TestInteractiveControls(unittest.TestCase):

    def test_start_pause_resume_reset_lifecycle(self):
        """TEST 1 to 4: Lifecycle of Start, Pause, Resume, and Reset."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=50.0)

        # TEST 1: Start
        self.assertEqual(engine.simulation_time, 0.0)
        snap1 = engine.step()
        self.assertGreater(snap1["time"], 0.0, "Clock must advance on step.")
        self.assertGreater(engine.ego.y, 0.0, "Vehicle must move forward.")

        # TEST 2: Pause
        paused_time = engine.simulation_time
        paused_y = engine.ego.y
        # In paused state, engine.is_active = False
        engine.is_active = False
        snap_pause = engine.step()
        self.assertEqual(snap_pause["time"], paused_time, "Clock must freeze when paused.")
        self.assertEqual(engine.ego.y, paused_y, "Vehicle position must freeze when paused.")

        # TEST 3: Resume
        engine.is_active = True
        snap_resume = engine.step()
        self.assertGreater(snap_resume["time"], paused_time, "Clock must resume advancing.")
        self.assertGreater(engine.ego.y, paused_y, "Vehicle movement must resume.")

        # TEST 4: Reset
        engine.reset(initial_speed_kmh=80.0, front_dist=50.0)
        self.assertEqual(engine.simulation_time, 0.0, "Simulation clock must be 0 after reset.")
        self.assertEqual(engine.ego.y, 0.0, "Vehicle position must return to 0.")
        self.assertEqual(len(engine.telemetry_history), 0, "Telemetry history must be cleared.")

    def test_blind_spot_and_lane_change_intervention(self):
        """TEST 5 & 6: Blind-spot warnings and steering intervention."""
        engine = SafetyEngine(initial_speed_kmh=60.0, front_obstacle_dist=80.0)

        # TEST 5: Left blind spot + left lane change
        engine.surrounding_vehicles = [{"id": "L", "lane": "LEFT", "x": -3.6, "y": -2.0, "speed": 18.0}]
        engine.driver_lane_intent = "LEFT"
        snap = engine.step()
        self.assertEqual(snap["blind_spot"]["left_blind_spot"], "HAZARD DETECTED")
        self.assertTrue(snap["blind_spot"]["unsafe_lane_change"])
        self.assertTrue(snap["blind_spot"]["steering_intervention_active"])

        # TEST 6: Right blind spot + right lane change
        engine.surrounding_vehicles = [{"id": "R", "lane": "RIGHT", "x": 3.6, "y": -1.5, "speed": 18.0}]
        engine.driver_lane_intent = "RIGHT"
        snap_r = engine.step()
        self.assertEqual(snap_r["blind_spot"]["right_blind_spot"], "HAZARD DETECTED")
        self.assertTrue(snap_r["blind_spot"]["unsafe_lane_change"])
        self.assertTrue(snap_r["blind_spot"]["steering_intervention_active"])

    def test_aeb_collision_risk_and_braking(self):
        """TEST 7: Front obstacle collision risk and autonomous braking."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=20.0, road_condition="Dry")
        # Step until AEB triggers
        snap = engine.step()
        aeb = snap["active_aeb"]
        self.assertTrue(aeb["braking_active"], "AEB must activate for close obstacle at 80 km/h.")
        self.assertIn(aeb["warning_level"], ["CRITICAL", "WARNING"])

    def test_accident_detection_and_sos(self):
        """TEST 8: Accident trigger, SOS payload generation, and simulated family SMS."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=20.0)
        engine.set_emergency_contact("Jane Doe", "+1-999-888-7777")
        engine.manual_crash_trigger = True
        snap = engine.step()
        acc = snap["accident"]
        alert = snap["emergency_alert"]

        self.assertTrue(acc["accident_confirmed"], "Accident must be confirmed.")
        self.assertTrue(alert["alert_generated"], "Emergency alert must be generated.")
        self.assertEqual(alert["dispatch_status"], "DELIVERED_TO_EMS")

        # Check simulated smartphone SMS payload
        sms = alert["payload"]["simulated_sms"]
        self.assertEqual(sms["recipient_name"], "Jane Doe")
        self.assertEqual(sms["recipient_phone"], "+1-999-888-7777")
        self.assertIn("🚨 URGENT: Vehicle ADAS detected", sms["message_body"])
        self.assertIn("https://www.google.com/maps?q=", sms["maps_url"])
        self.assertEqual(sms["status"], "DELIVERED")

    def test_graphs_and_table_data_generation(self):
        """TEST 9: Verification that charts use real simulation data."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=40.0)
        for _ in range(10):
            engine.step()

        self.assertEqual(len(engine.telemetry_history), 10)
        f1, f2, f3, f4, f5 = create_bottom_panel_charts(
            engine.telemetry_history, 80.0, 40.0, 1.8, "Wet"
        )
        self.assertIsNotNone(f1)
        self.assertIsNotNone(f2)
        self.assertIsNotNone(f3)
        self.assertIsNotNone(f4)
        self.assertIsNotNone(f5)

        table_df = calculate_strategy_comparison_table(80.0, 40.0, "Wet")
        self.assertEqual(len(table_df), 3)

    def test_repeated_scenario_cycling(self):
        """TEST 10: Seamless repeated scenario cycling without stalling or stopping."""
        engine = SafetyEngine(initial_speed_kmh=80.0, front_obstacle_dist=50.0, road_condition="Dry")
        for cycle in range(3):
            # Run approach until stop or 80 steps max
            for _ in range(80):
                snap = engine.step()
                if snap["safe_stop_verified"] or snap["ego_state"]["is_stopped"]:
                    break
            self.assertTrue(snap["safe_stop_verified"] or snap["ego_state"]["is_stopped"])
            # Rearm for next cycle
            engine.rearm_scenario(80.0, 50.0)
            self.assertFalse(engine.ego.is_stopped)
            self.assertEqual(engine.ego.speed, 80.0 / 3.6)
            self.assertEqual(engine.obstacle_y, 50.0)
        # Verify history accumulated smoothly across multiple cycles
        self.assertGreater(len(engine.telemetry_history), 50)

    def test_cockpit_3d_generation(self):
        """TEST 11: Autonomous Drive Lab 60 FPS 3D cockpit HTML generation."""
        from core.scenarios import run_deterministic_scenario
        from dashboard.cockpit import generate_autonomous_lab_cockpit_html

        res = run_deterministic_scenario("Vehicle in the right blind spot", duration_s=10.0)
        html = generate_autonomous_lab_cockpit_html(res, is_running=True)
        self.assertIn("Autonomous Drive Lab", html)
        self.assertIn("Sensor fusion", html)
        self.assertIn("Simulated road view", html)
        self.assertIn("Driving decision", html)
        self.assertIn("Scenario timeline and results", html)
        self.assertIn("window.onAdasTick", html)


if __name__ == "__main__":
    unittest.main()
