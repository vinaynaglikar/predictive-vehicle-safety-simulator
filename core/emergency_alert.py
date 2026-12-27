"""
Automated Emergency SOS and Alert System
Generates standardized simulated eCall / NG-911 crash telematics payloads:
- Simulated GPS geolocation with real-time drift.
- Vehicle Identification Number (VIN) & telemetry snapshot.
- Impact severity, delta-V, and black-box payload transmission.
- Dispatch status workflow (Simulated, zero external network calls).
"""

from datetime import datetime, timezone
from typing import Dict, Any
import json
from config.settings import (
    VEHICLE_ID,
    VEHICLE_MODEL,
    EMERGENCY_CONTACT_NAME,
    EMERGENCY_CONTACT_PHONE,
    DEFAULT_LATITUDE,
    DEFAULT_LONGITUDE
)


class EmergencyAlertSystem:
    """
    Simulates automated onboard vehicle SOS alert dispatch.
    Strictly isolated and simulated — does NOT contact real emergency services.
    """

    def __init__(
        self,
        vin: str = VEHICLE_ID,
        vehicle_model: str = VEHICLE_MODEL,
        latitude: float = DEFAULT_LATITUDE,
        longitude: float = DEFAULT_LONGITUDE
    ):
        self.vin = vin
        self.vehicle_model = vehicle_model
        self.latitude = latitude
        self.longitude = longitude
        self.contact_name = EMERGENCY_CONTACT_NAME
        self.contact_phone = EMERGENCY_CONTACT_PHONE
        
        self.alert_generated = False
        self.alert_payload: Dict[str, Any] = {}
        self.dispatch_status = "STANDBY"  # "STANDBY", "TRANSMITTING", "DELIVERED_TO_EMS"

    def set_emergency_contact(self, name: str, phone: str):
        """Configure dynamic recipient contact details from dashboard control panel."""
        self.contact_name = name or EMERGENCY_CONTACT_NAME
        self.contact_phone = phone or EMERGENCY_CONTACT_PHONE

    def trigger_sos_alert(
        self,
        crash_data: Dict[str, Any],
        road_condition: str,
        current_speed_kmh: float
    ) -> Dict[str, Any]:
        """
        Constructs and dispatches the simulated eCall / emergency payload.
        """
        self.alert_generated = True
        self.dispatch_status = "DELIVERED_TO_EMS"

        timestamp = crash_data.get("timestamp") or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        severity = crash_data.get("severity", "SEVERE IMPACT")
        peak_g = crash_data.get("peak_decel_g", 0.0)
        delta_v = crash_data.get("delta_v_kmh", 0.0)

        # Determine airbag deployment status based on impact severity
        airbags_deployed = severity in ["MODERATE COLLISION", "SEVERE IMPACT", "CRITICAL / FATAL RISK"]
        airbag_str = "deployed" if airbags_deployed else "not triggered"

        # Generate realistic Google Maps link and family SMS text
        maps_url = f"https://www.google.com/maps?q={self.latitude:.6f},{self.longitude:.6f}"
        sms_text = (
            f"🚨 URGENT: Vehicle ADAS detected a {severity} at "
            f"{self.latitude:.4f}°N, {self.longitude:.4f}°E. Airbags {airbag_str}. "
            f"Paramedics have been dispatched. View location: {maps_url}"
        )

        recipient_name = getattr(self, "contact_name", EMERGENCY_CONTACT_NAME)
        recipient_phone = getattr(self, "contact_phone", EMERGENCY_CONTACT_PHONE)

        self.alert_payload = {
            "message_type": "AUTOMATIC_CRASH_NOTIFICATION_ECALL",
            "protocol_version": "SAE_J2630_SIM_v2.4",
            "dispatch_status": self.dispatch_status,
            "timestamp": timestamp,
            "vehicle_telematics": {
                "vin": self.vin,
                "model": self.vehicle_model,
                "pre_impact_speed_kmh": round(current_speed_kmh + delta_v, 1),
                "post_impact_speed_kmh": round(current_speed_kmh, 1),
                "road_surface_condition": road_condition
            },
            "crash_metrics": {
                "severity_grade": severity,
                "peak_impact_deceleration_g": peak_g,
                "delta_velocity_kmh": delta_v,
                "airbag_status": "DEPLOYED (Front & Side Curtain)" if airbags_deployed else "NOT_TRIGGERED",
                "confirmation_latency_ms": crash_data.get("confirmation_time_ms", 120.0),
                "confidence_score": "99.8% (Multi-Sensor Fused)"
            },
            "geolocation": {
                "latitude": round(self.latitude, 6),
                "longitude": round(self.longitude, 6),
                "altitude_m": 42.5,
                "street_reference": "Automotive Safety Proving Ground - Lane 2 (Simulated GPS)",
                "maps_url": maps_url
            },
            "emergency_routing": {
                "primary_responder": EMERGENCY_CONTACT_NAME,
                "dispatch_hotline": EMERGENCY_CONTACT_PHONE,
                "triage_recommendation": "IMMEDIATE DISPATCH REQUIRED" if severity != "MINOR IMPACT" else "ASSESS ROADSIDE ASSISTANCE"
            },
            "simulated_sms": {
                "recipient_name": recipient_name,
                "recipient_phone": recipient_phone,
                "message_body": sms_text,
                "maps_url": maps_url,
                "airbags_deployed": airbags_deployed,
                "severity": severity,
                "status": "DELIVERED",
                "delivery_time": timestamp
            }
        }

        return self.alert_payload

    def get_alert_summary(self) -> Dict[str, Any]:
        """Returns the active alert payload."""
        return {
            "alert_generated": self.alert_generated,
            "dispatch_status": self.dispatch_status,
            "payload": self.alert_payload
        }

    def reset(self):
        """Reset emergency alert state."""
        self.alert_generated = False
        self.dispatch_status = "STANDBY"
        self.alert_payload = {}
