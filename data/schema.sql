-- Telemetry and Black-Box Event Log Database Schema
CREATE TABLE IF NOT EXISTS telemetry_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    sim_time REAL NOT NULL,
    ego_speed_kmh REAL NOT NULL,
    acceleration_g REAL NOT NULL,
    obstacle_distance REAL NOT NULL,
    ttc REAL NOT NULL,
    road_condition TEXT NOT NULL,
    friction_coeff REAL NOT NULL,
    aeb_strategy TEXT NOT NULL,
    braking_stage TEXT NOT NULL,
    left_blind_spot TEXT NOT NULL,
    right_blind_spot TEXT NOT NULL,
    crash_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS crash_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_timestamp TEXT NOT NULL,
    vin TEXT NOT NULL,
    severity_grade TEXT NOT NULL,
    peak_decel_g REAL NOT NULL,
    delta_v_kmh REAL NOT NULL,
    confirmation_latency_ms REAL NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    dispatch_status TEXT NOT NULL
);
