"""
Dummy hardware functions.
FUTURE: Replace these with real integrations:
 - ESP32-CAM video: start/stop via HTTP, RTSP, or MQTT commands.
 - GPS: read from device, mobile app, or a tracking module (e.g., NEO-6M) via MQTT/HTTP.
 - Heartbeat: pulse sensor reading via ADC on ESP32 -> publish to MQTT -> backend subscribes.
 - Battery: from the phone (client-side), wearable, or a MCU ADC reading.
"""

def start_video() -> str:
    # FUTURE: Send a command to ESP32-CAM or your streaming server
    return "Video started (dummy)"

def stop_video() -> str:
    # FUTURE: Stop ESP32-CAM stream or stop ingest on your server
    return "Video stopped (dummy)"

def get_battery() -> int:
    # FUTURE: Pull from device API or last known reading from DB
    return 78  # %

def get_heartbeat() -> int:
    # FUTURE: Subscribe to MQTT topic 'devices/<id>/heartbeat' and read latest
    return 85  # BPM

def get_location() -> dict:
    # FUTURE: Return the latest GPS coordinates from your tracker (MQTT/HTTP)
    return {"lat": 17.385, "lng": 78.486}
