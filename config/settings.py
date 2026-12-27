"""
Vehicle Safety Project - Global Configuration & Automotive Parameters
Defines standard SAE/ISO ADAS thresholds, road friction models, and visualization themes.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

# ==========================================
# ROAD FRICTION COEFFICIENTS (mu)
# Based on ISO 21994 / SAE J299 standards
# ==========================================
ROAD_FRICTION = {
    "Dry": 0.85,       # High adherence asphalt / concrete (0.8 - 0.9)
    "Wet": 0.50,       # Wet asphalt with moderate water depth (0.45 - 0.55)
    "Slippery": 0.20   # Icy, packed snow, or hydroplaning conditions (0.15 - 0.25)
}

# Standard Gravitational Acceleration (m/s^2)
GRAVITY = 9.80665

# ==========================================
# VEHICLE MECHANICAL & SENSOR DELAYS
# ==========================================
DEFAULT_SENSOR_DELAY = 0.080     # 80 ms (Automotive Radar/Lidar cycle time)
DEFAULT_ACTUATOR_DELAY = 0.150   # 150 ms (Hydraulic brake buildup delay)
HUMAN_REACTION_TIME = 1.300      # 1.3 s (Average human surprise reaction time)

# ==========================================
# AEB BRAKING STRATEGIES & DECELERATION LIMITS
# ==========================================
# Max comfortable human deceleration: ~3.5 m/s^2
# Max conventional panic deceleration: ~6.5 m/s^2 (subject to road friction)
# Fixed-threshold AEB: Constant triggered deceleration
FIXED_AEB_DECELERATION = 6.0    # m/s^2
FIXED_AEB_TTC_THRESHOLD = 1.8   # seconds

# Proposed Adaptive AEB multi-stage thresholds (Time to Collision in seconds)
TTC_FCW_THRESHOLD = 2.8         # Forward Collision Warning (Visual/Audio Alert)
TTC_STAGE1_BRAKE = 2.0          # Stage 1: Partial Comfort Braking (~40% max decel)
TTC_STAGE2_BRAKE = 1.4          # Stage 2: Full Emergency Autonomous Braking (100% available friction)

# Minimum safe margin distance after full stop (meters)
SAFETY_BUFFER_DISTANCE = 2.0

# ==========================================
# BLIND SPOT DETECTION (BSD & LCA)
# ISO 17387: Lane Change Decision Aid Systems
# ==========================================
# Blind spot zone geometry relative to Ego vehicle center (meters)
BSD_ZONE_X_MIN = -3.8           # Lateral offset left lane
BSD_ZONE_X_MAX = -1.8
BSD_ZONE_Y_MIN = -5.0           # Longitudinal rear boundary
BSD_ZONE_Y_MAX = 2.0            # Longitudinal front door boundary

BSD_TTC_THRESHOLD = 2.5         # Lane Change Assist warning TTC threshold (s)
BSD_WARNING_DISTANCE = 12.0     # Active warning perimeter (m)
LANE_WIDTH = 3.6                # Standard highway lane width (m)

# ==========================================
# ACCIDENT DETECTION & CRASH SENSING
# ECE R94 / FMVSS 208 derived thresholds
# ==========================================
CRASH_DECEL_THRESHOLD_G = 3.8   # >= 3.8 g deceleration peak indicates violent impact
CRASH_CONFIRMATION_WINDOW = 0.15# 150 ms sensor fusion validation window
CRASH_DELTA_V_THRESHOLD = 5.0   # Velocity drop >= 5 m/s (18 km/h) in crash window

# Simulated Vehicle Identity & SOS Metadata
VEHICLE_ID = "VIN-AGY-2026-X88"
VEHICLE_MODEL = "Apex Cyber-GT ADAS v4.2"
EMERGENCY_CONTACT_NAME = "Central Emergency Response Center (Simulated)"
EMERGENCY_CONTACT_PHONE = "+1-800-555-0199"
DEFAULT_LATITUDE = 12.9716
DEFAULT_LONGITUDE = 77.5946

# ==========================================
# UI/UX FUTURISTIC DARK NAVY PALETTE
# Matching ADAS reference design
# ==========================================
COLORS = {
    "bg_dark": "#070C18",
    "card_dark": "#0B1326",
    "card_border": "#132544",
    "card_border_glow": "#00E5FF33",
    "accent_blue": "#007BFF",
    "accent_cyan": "#00E5FF",
    "safe_green": "#00E676",
    "warn_yellow": "#FFD600",
    "danger_red": "#FF1744",
    "text_primary": "#FFFFFF",
    "text_secondary": "#8A99AD",
    "lane_marker": "#FFFFFF",
    "road_surface": "#1A2234"
}
