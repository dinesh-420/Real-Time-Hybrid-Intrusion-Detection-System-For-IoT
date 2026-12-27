
from flask import Flask, request, jsonify, render_template, send_from_directory
from datetime import datetime
import subprocess
import os
import sys
import json

app = Flask(__name__)

# === PATH CONFIGURATION ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(BASE_DIR, "sensor_data.log")
ALERT_FILE = os.path.join(BASE_DIR, "alerts.log")
IDS_FILE = os.path.join(BASE_DIR, "ids_engine.py")

# === IDS PROCESS ===
ids_process = None


def start_ids():
    global ids_process

    # Create log file if it doesn't exist
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, "a").close()

    if not os.path.exists(IDS_FILE):
        print("[ERROR] ids_engine.py not found!")
        return

    try:
        ids_process = subprocess.Popen(
            [sys.executable, IDS_FILE],
            cwd=BASE_DIR
        )

        print("[INFO] IDS engine started.")

    except Exception as e:
        print(f"[ERROR] Could not start IDS engine: {e}")


# === DASHBOARD DATA ===
def get_dashboard_data():

    alerts = []
    threat_summary = {}

    if os.path.exists(ALERT_FILE):

        with open(ALERT_FILE, "r") as f:

            for line in f:

                if "[ALERT]" not in line:
                    continue

                try:
                    parts = line.split("|", 1)

                    timestamp = parts[0].replace("[ALERT]", "").strip()
                    alert_msg = parts[1].strip()

                    alerts.append({
                        "timestamp": timestamp,
                        "message": alert_msg
                    })

                    # Classify alert types
                    if "High Temperature" in alert_msg:
                        threat_type = "High Temperature"

                    elif "Low Temperature" in alert_msg:
                        threat_type = "Low Temperature"

                    elif "Humidity" in alert_msg:
                        threat_type = "Humidity"

                    elif "Motion" in alert_msg:
                        threat_type = "Motion"

                    elif "Malware Delivery" in alert_msg:
                        threat_type = "Malware Delivery"

                    elif "Unauthorized Access" in alert_msg:
                        threat_type = "Unauthorized Access"

                    elif "SYN Flood" in alert_msg:
                        threat_type = "SYN Flood"

                    elif "Anomaly" in alert_msg:
                        threat_type = "Anomaly"

                    else:
                        threat_type = "Other"

                    threat_summary[threat_type] = (
                        threat_summary.get(threat_type, 0) + 1
                    )

                except Exception as e:
                    print(f"[ERROR] Alert parsing error: {e}")

    return alerts, threat_summary


# === HOME PAGE ===
@app.route('/')
def index():

    return render_template("dashboard.html")


# === DASHBOARD ===
@app.route('/dashboard')
def dashboard():

    alerts, threat_summary = get_dashboard_data()

    return render_template(
        "dashboard.html",
        alerts=alerts,
        threat_summary=threat_summary
    )


# === RECEIVE SENSOR DATA ===
@app.route('/sensordata', methods=['POST'])
def receive_data():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "fail",
            "message": "Invalid or missing JSON data"
        }), 400

    try:

        # Read sensor values
        temperature = data.get("temperature")
        humidity = data.get("humidity")
        motion = data.get("motion", 0)
        payload = data.get("payload", "")

        # Validate motion reading
        motion = int(motion)

        if motion not in (0, 1):
            return jsonify({
                "status": "fail",
                "message": "Motion must be 0 or 1"
            }), 400

        # Preserve incoming data
        data["motion"] = motion
        data["log_timestamp"] = datetime.utcnow().strftime(
            '%Y-%m-%d %H:%M:%S UTC'
        )

        # Save sensor readings as JSONL
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(data) + "\n")

        print(
            f"[LOG] Temperature: {temperature}, "
            f"Humidity: {humidity}, "
            f"Motion: {motion}"
        )

        print(f"[LOG] Payload: {payload}")

        return jsonify({
            "status": "success",
            "message": "Sensor data received",
            "temperature": temperature,
            "humidity": humidity,
            "motion": motion
        }), 200

    except (ValueError, TypeError) as e:

        return jsonify({
            "status": "fail",
            "message": f"Invalid sensor data: {e}"
        }), 400

    except Exception as e:

        print(f"[ERROR] {e}")

        return jsonify({
            "status": "error",
            "message": "Internal server error"
        }), 500


# === GET ALERTS ===
@app.route('/get_alerts')
def get_alerts():

    if not os.path.exists(ALERT_FILE):
        return "No alerts yet.", 200

    with open(ALERT_FILE, "r") as f:
        return f.read(), 200


# === GET SENSOR LOGS ===
@app.route('/get_logs')
def get_logs():

    if not os.path.exists(LOG_FILE):
        return "No logs yet.", 200

    with open(LOG_FILE, "r") as f:
        return f.read(), 200


# === FAVICON ===
@app.route('/favicon.ico')
def favicon():

    return send_from_directory(
        os.path.join(BASE_DIR, 'static'),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon'
    )


# === START FLASK APPLICATION ===
if __name__ == '__main__':

    print("[INFO] Starting Flask server...")

    start_ids()

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False
    )
