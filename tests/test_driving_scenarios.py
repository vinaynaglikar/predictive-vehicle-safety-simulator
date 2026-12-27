"""
Deterministic validation test suite for the 9 selectable driving scenarios,
sensor failure handling, explainable decision outputs, timeline recording,
and 3D visualization overlays.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.scenarios import SCENARIO_NAMES, run_deterministic_scenario
from dashboard.cockpit import generate_autonomous_lab_cockpit_html


class TestDrivingScenarios(unittest.TestCase):

    def test_all_nine_scenarios_registered_and_deterministic(self):
        self.assertEqual(len(SCENARIO_NAMES), 9)
        for name in SCENARIO_NAMES:
            run_a = run_deterministic_scenario(name)
            run_b = run_deterministic_scenario(name)
            self.assertEqual(run_a["summary"], run_b["summary"], f"{name} must be deterministic.")
            self.assertEqual(run_a["timeline"], run_b["timeline"], f"{name} timeline must be deterministic.")
            self.assertEqual(run_a["summary"]["duration_s"], 15.0)
            self.assertGreater(len(run_a["frames"]), 250)
            self.assertIn("Step 1/3", run_a["frames"][0]["stage_banner"])
            self.assertIn("Step 3/3", run_a["frames"][-1]["stage_banner"])

    def test_1_normal_lane_following(self):
        res = run_deterministic_scenario("Normal lane following", duration_s=10.0)
        self.assertEqual(res["summary"]["collision_status"], "No collision")
        self.assertEqual(res["summary"]["lane_change_blocked"], "No")
        self.assertEqual(res["summary"]["detection_to_intervention_s"], "Unavailable")
        self.assertEqual(len(res["timeline"]), 0)

    def test_2_left_blind_spot_blocks_left_lane_change(self):
        res = run_deterministic_scenario("Vehicle in the left blind spot", duration_s=10.0)
        self.assertEqual(res["summary"]["lane_change_blocked"], "Yes (Left)")
        blocked_frames = [f for f in res["frames"] if f["unsafe_lane_change"]]
        self.assertTrue(any("left blind spot" in f["prohibited_text"].lower() for f in blocked_frames))
        event_types = [e["event_type"] for e in res["timeline"]]
        self.assertIn("HAZARD_DETECTED", event_types)
        self.assertIn("INTERVENTION", event_types)
        self.assertIn("HAZARD_CLEARED", event_types)

    def test_3_right_blind_spot_blocks_right_lane_change(self):
        res = run_deterministic_scenario("Vehicle in the right blind spot", duration_s=10.0)
        self.assertEqual(res["summary"]["lane_change_blocked"], "Yes (Right)")
        blocked_frames = [f for f in res["frames"] if f["unsafe_lane_change"]]
        self.assertTrue(any("right blind spot" in f["prohibited_text"].lower() for f in blocked_frames))

    def test_4_both_blind_spots_occupied_holds_ego_lane(self):
        res = run_deterministic_scenario("Vehicles in both blind spots", duration_s=10.0)
        self.assertEqual(res["summary"]["lane_change_blocked"], "Yes (Left & Right)")
        self.assertEqual(res["summary"]["collision_status"], "No collision")
        hold_frames = [f for f in res["frames"] if f["both_occupied"] and f["unsafe_lane_change"]]
        self.assertGreater(len(hold_frames), 0)
        for f in hold_frames:
            # Verify lateral lane position stays centered (no steering into either occupied lane)
            self.assertLess(abs(f["ego_x"]), 0.25)
            self.assertIn("both blind spots occupied", f["prohibited_text"].lower())

    def test_5_fast_vehicle_approaching_from_behind(self):
        res = run_deterministic_scenario("Fast vehicle approaching from behind", duration_s=10.0)
        self.assertEqual(res["summary"]["lane_change_blocked"], "Yes (Left)")
        blocked_frames = [f for f in res["frames"] if f["unsafe_lane_change"]]
        self.assertTrue(
            any("approaching from behind" in f["prohibited_text"].lower() for f in blocked_frames),
            "Must explain that left lane change is blocked due to vehicle approaching from behind.",
        )
        # Nearby vehicle must actually advance from rear (-11.5m) past ego (>0m)
        rear_rel_ys = [f["nearby"][0]["rel_y"] for f in res["frames"] if f["nearby"]]
        self.assertLess(rear_rel_ys[0], -5.0)
        self.assertGreater(rear_rel_ys[-1], 10.0)

    def test_6_lead_vehicle_braking_suddenly(self):
        res = run_deterministic_scenario("Lead vehicle braking suddenly", duration_s=10.0)
        self.assertEqual(res["summary"]["collision_status"], "No collision")
        self.assertIsInstance(res["summary"]["minimum_clearance_m"], float)
        self.assertGreater(res["summary"]["minimum_clearance_m"], 0.5)
        self.assertTrue(any(f["braking_active"] for f in res["frames"]))
        self.assertIsInstance(res["summary"]["detection_to_intervention_s"], float)

    def test_7_wet_road_reduced_grip(self):
        res = run_deterministic_scenario("Wet road with reduced grip", duration_s=10.0)
        self.assertEqual(res["frames"][0]["road_condition"], "Wet")
        self.assertEqual(res["summary"]["collision_status"], "No collision")
        self.assertIsInstance(res["summary"]["minimum_clearance_m"], float)
        self.assertGreater(res["summary"]["minimum_clearance_m"], 0.5)

    def test_8_radar_failure_marks_unavailable_metrics(self):
        res = run_deterministic_scenario(
            "Camera or radar sensor failure",
            sensor_fault_mode="Radar",
            duration_s=10.0,
        )
        self.assertEqual(res["summary"]["minimum_clearance_m"], "Unavailable")
        self.assertEqual(res["summary"]["collision_status"], "Unavailable")
        degraded = [f for f in res["frames"] if not f["radar_ok"]]
        self.assertGreater(len(degraded), 10)
        for f in degraded:
            self.assertIsNone(f["ttc"])
            self.assertIsNone(f["stop_dist"])
            self.assertTrue(f["degraded_sensing"])

    def test_8b_camera_failure_degrades_lane_tracking(self):
        res = run_deterministic_scenario(
            "Camera or radar sensor failure",
            sensor_fault_mode="Camera",
            duration_s=10.0,
        )
        degraded = [f for f in res["frames"] if not f["camera_ok"]]
        self.assertGreater(len(degraded), 10)
        self.assertTrue(all(f["degraded_sensing"] for f in degraded))
        self.assertTrue(all(f["radar_ok"] for f in degraded))
        self.assertEqual(res["summary"]["collision_status"], "No collision")

    def test_9_false_obstacle_detection_near_barrier(self):
        res = run_deterministic_scenario("False obstacle detection near a barrier", duration_s=10.0)
        echo_frames = [f for f in res["frames"] if f["false_barrier_echo"]]
        self.assertGreater(len(echo_frames), 5)
        self.assertEqual(res["summary"]["minimum_clearance_m"], "Unavailable")
        event_types = [e["event_type"] for e in res["timeline"]]
        self.assertIn("HAZARD_DETECTED", event_types)
        self.assertIn("HAZARD_CLEARED", event_types)

    def test_cockpit_overlays_paths_and_timeline_present(self):
        for name in SCENARIO_NAMES:
            for fault in (["Radar", "Camera"] if name == "Camera or radar sensor failure" else ["Radar"]):
                res = run_deterministic_scenario(name, sensor_fault_mode=fault)
                html = generate_autonomous_lab_cockpit_html(res, is_running=False)
                self.assertIn("Planned path", html)
                self.assertIn("Current path", html)
                self.assertIn("Sensor rays", html)
                self.assertIn("Detection overlays", html)
                self.assertIn("Scenario timeline and results", html)
                self.assertIn("roadsidePoles", html)
                self.assertIn("vp-stage-pill", html)
                self.assertIn("setOverlaysVisible", html)
                self.assertIn("simControl", html)


if __name__ == "__main__":
    unittest.main()
