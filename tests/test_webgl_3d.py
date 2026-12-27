"""
Validation test suite for 3D WebGL Perspective Engine (simulation_3d/webgl_fallback_3d.py)
Validates all required scenarios:
1. Dry road with obstacle at 50 m
2. Wet road at 70 km/h with braking active
3. Left hazard present (placed at +X = driver's left)
4. Right hazard present (placed at -X = driver's right)
5. Critical AEB warning (red radar cone with pulsing opacity)
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from simulation_3d.webgl_fallback_3d import generate_webgl_3d_html


class TestWebGL3D(unittest.TestCase):

    def test_case_1_dry_road_obstacle_50m(self):
        """Case 1: Dry road with obstacle at 50m."""
        html = generate_webgl_3d_html(
            ego_speed_kmh=60.0,
            obstacle_distance=50.0,
            road_condition="Dry",
            aeb_warning="SAFE",
            left_hazard=False,
            right_hazard=False,
            braking_active=False
        )
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("0x242a35", html, "Dry road color hex must match matte asphalt.")
        self.assertIn("Dry (μ=0.85)", html)
        self.assertIn("obsDistance = 50.0", html)
        self.assertIn("#00E5FF", html, "Radar must be cyan for safe status.")
        self.assertIn("SAFE CLEAR", html)

    def test_case_2_wet_road_70kmh_braking_active(self):
        """Case 2: Wet road at 70 km/h with active braking."""
        html = generate_webgl_3d_html(
            ego_speed_kmh=70.0,
            obstacle_distance=35.0,
            road_condition="Wet",
            aeb_warning="WARNING",
            left_hazard=False,
            right_hazard=False,
            braking_active=True
        )
        self.assertIn("0x101622", html, "Wet road color hex must match glossy asphalt.")
        self.assertIn("Wet (μ=0.50)", html)
        self.assertIn("egoSpeedKMH = 70.0", html)
        self.assertIn("isBraking = true", html)
        self.assertIn("egoGroup.rotation.x = -0.052", html, "Car must pitch forward (nose-dive) during braking.")
        self.assertIn("0xFF1744", html, "Brake lights must be bright crimson.")
        self.assertIn("AUTONOMOUS BRAKING ACTIVE", html)

    def test_case_3_left_hazard(self):
        """Case 3: Left hazard vehicle (must be placed at +X = 3.6)."""
        html = generate_webgl_3d_html(
            ego_speed_kmh=80.0,
            obstacle_distance=60.0,
            road_condition="Dry",
            aeb_warning="SAFE",
            left_hazard=True,
            right_hazard=False,
            braking_active=False
        )
        self.assertIn("hasLeftHazard = true", html)
        self.assertIn("hasRightHazard = false", html)
        self.assertIn("createBlindSpotZone(3.6, hasLeftHazard)", html, "Left zone must be at +X (+3.6m).")
        self.assertIn("createBlindSpotZone(-3.6, hasRightHazard)", html, "Right zone must be at -X (-3.6m).")

    def test_case_4_right_hazard(self):
        """Case 4: Right hazard vehicle (must be placed at -X = -3.6)."""
        html = generate_webgl_3d_html(
            ego_speed_kmh=80.0,
            obstacle_distance=60.0,
            road_condition="Dry",
            aeb_warning="SAFE",
            left_hazard=False,
            right_hazard=True,
            braking_active=False
        )
        self.assertIn("hasLeftHazard = false", html)
        self.assertIn("hasRightHazard = true", html)

    def test_case_5_critical_aeb_warning(self):
        """Case 5: Critical AEB warning."""
        html = generate_webgl_3d_html(
            ego_speed_kmh=80.0,
            obstacle_distance=15.0,
            road_condition="Slippery",
            aeb_warning="CRITICAL",
            left_hazard=False,
            right_hazard=False,
            braking_active=True
        )
        self.assertIn("#FF1744", html, "Radar cone must be red for critical hazard.")
        self.assertIn("CRITICAL HAZARD", html)
        self.assertIn("isCritical", html)
        self.assertIn("coneMat.opacity = 0.25 + 0.3 * pulse", html, "Critical radar cone must pulse.")

    def test_camera_modes_and_persistence(self):
        """Verify camera toolbar, sessionStorage persistence, and fallback handling."""
        html = generate_webgl_3d_html(60.0, 40.0, "Dry", "SAFE", False, False, False)
        self.assertIn("btn-chase", html)
        self.assertIn("btn-top", html)
        self.assertIn("btn-hood", html)
        self.assertIn("sessionStorage.getItem('adas_3d_cam_state')", html, "Must remember camera angle in sessionStorage.")
        self.assertIn("sessionStorage.setItem('adas_3d_cam_state'", html)
        self.assertIn("fallback-card", html, "Must provide graceful fallback if WebGL unavailable.")
        self.assertIn("rotateX(-Math.PI / 2)", html, "Radar cone must widen from ego front bumper towards obstacle.")

    def test_minimalist_demo_visual_elements(self):
        """Verify minimalist skyline, LiDAR fan rays, glowing lane lines, and obstacle marker."""
        html = generate_webgl_3d_html(45.0, 12.4, "Dry", "SAFE", False, False, False)
        self.assertIn("skylineGroup", html)
        self.assertIn("rayLines", html)
        self.assertIn("leftTrackLine", html)
        self.assertIn("OBSTACLE", html)
        self.assertIn("LANE TRACKING: ACTIVE", html)


if __name__ == "__main__":
    unittest.main()
