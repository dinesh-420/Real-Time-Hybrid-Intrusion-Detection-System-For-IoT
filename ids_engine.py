
import time
import re
import json
from datetime import datetime, timezone

from telegram_alert import send_telegram_alert


# ==================================================
# CONFIGURATION
# ==================================================

LOG_FILE = "sensor_data.log"
ALERT_LOG = "alerts.log"

baseline_start_time = time.time()
baseline_duration = 300  

baseline_data = {
    "temperature": [],
    "humidity": []
}

baseline_learned = False
anomaly_thresholds = {}

# Motion tracking
previous_motion = 0


# ==================================================
# ATTACK SIGNATURES
# ==================================================

attack_signatures = {
    "SQL Injection": r"SELECT\s+\*\s+FROM|UNION\s+SELECT|INSERT\s+INTO",
    "Command Injection": r"sudo\s+rm\s+-rf|wget\s+http",
    "Unauthorized Access": r"unauthorized\s+access|access\s+denied",
    "Login Failure": r"admin\s+login\s+failed|invalid\s+password",
    "Malicious Script": r"<script>|alert\(|eval\(",
    "XSS Attack": r"<script>|onerror=|onload=",
    "DoS Attack": r"SYN\s+FLOOD|DoS\s+DETECTED|UDP\s+FLOOD",
    "Spoofed IP": r"spoofed\s+IP|invalid\s+MAC",
    "Reverse Shell": r"bash\s+-i|nc\s+-e|sh\s+<",
    "Path Traversal": r"\.\./\.\./|etc/passwd",
    "Port Scan": r"nmap|masscan",
    "Brute Force": r"password\s+attempt|multiple\s+failures",
    "DNS Tunneling": r"dnscat|iodine",
    "Data Exfiltration": r"base64\s+dump|ftp\s+upload",
    "ARP Spoofing": r"duplicate\s+MAC|gratuitous\s+ARP",
    "Fake Sensor": r"sensor\s+ID\s+unknown|fake\s+reading",
    "Payload Upload": r"/upload|file\s+transfer",
    "Config Tamper": r"setting\s+changed|config\s+overwrite",
    "Malware Delivery": r"payload\s+download|malicious\.exe",
    "System Recon": r"uname\s+-a|whoami|ps\s+aux"
}


# ==================================================
# ALERT FUNCTION
# ==================================================

def write_alert(alert_msg):

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    full_msg = f"[ALERT] {timestamp} | {alert_msg}"

    print(full_msg)

    try:
        with open(ALERT_LOG, "a", encoding="utf-8") as f:
            f.write(full_msg + "\n")

    except OSError as e:
        print(f"[!] Could not write alert log: {e}")

    try:
        send_telegram_alert(alert_msg)

    except Exception as e:
        print(f"[!] Telegram alert failed: {e}")


# ==================================================
# BASELINE LEARNING
# ==================================================

def update_baseline(temp, humidity):

    global baseline_learned
    global anomaly_thresholds

    if baseline_learned:
        return

    baseline_data["temperature"].append(temp)
    baseline_data["humidity"].append(humidity)

    if time.time() - baseline_start_time >= baseline_duration:

        if not baseline_data["temperature"]:
            return

        temp_avg = sum(baseline_data["temperature"]) / len(
            baseline_data["temperature"]
        )

        humid_avg = sum(baseline_data["humidity"]) / len(
            baseline_data["humidity"]
        )

        temp_std = (
            sum(
                (t - temp_avg) ** 2
                for t in baseline_data["temperature"]
            ) / len(baseline_data["temperature"])
        ) ** 0.5

        humid_std = (
            sum(
                (h - humid_avg) ** 2
                for h in baseline_data["humidity"]
            ) / len(baseline_data["humidity"])
        ) ** 0.5

        anomaly_thresholds["temp"] = (
            temp_avg - 2 * temp_std,
            temp_avg + 2 * temp_std
        )

        anomaly_thresholds["humid"] = (
            humid_avg - 2 * humid_std,
            humid_avg + 2 * humid_std
        )

        baseline_learned = True

        print("[+] Baseline learned successfully.")
        print(f"Temperature range: {anomaly_thresholds['temp']}")
        print(f"Humidity range: {anomaly_thresholds['humid']}")


# ==================================================
# TEMPERATURE AND HUMIDITY DETECTION
# ==================================================

def detect_anomalies(temp, humidity):

    # High temperature
    if temp > 35:
        write_alert(f"High Temperature Warning: {temp} C")

    # Low temperature
    if temp < 0:
        write_alert(f"Low Temperature Warning: {temp} C")

    # Statistical baseline detection
    if not baseline_learned:
        return

    t_low, t_high = anomaly_thresholds["temp"]
    h_low, h_high = anomaly_thresholds["humid"]

    if temp < t_low or temp > t_high:

        write_alert(
            f"Anomaly Detected: Temperature out of baseline range! "
            f"Current: {temp}"
        )

    if humidity < h_low or humidity > h_high:

        write_alert(
            f"Anomaly Detected: Humidity out of baseline range! "
            f"Current: {humidity}"
        )


# ==================================================
# MOTION DETECTION
# ==================================================

def detect_motion(motion):

    global previous_motion

    if motion == 1 and previous_motion == 0:

        write_alert("Motion Detected!")

    previous_motion = motion


# ==================================================
# SIGNATURE-BASED DETECTION
# ==================================================

def detect_signatures(line):

    for attack, pattern in attack_signatures.items():

        if re.search(pattern, line, re.IGNORECASE):

            write_alert(
                f"Signature-Based Detection: {attack} | "
                f"Log: {line.strip()}"
            )


# ==================================================
# MAIN MONITOR LOOP
# ==================================================

def monitor_logs():

    print("[+] IDS engine started. Monitoring logs for threats...")

    try:

        with open(LOG_FILE, "r", encoding="utf-8") as logfile:

            # Start monitoring new log entries
            logfile.seek(0, 2)

            while True:

                line = logfile.readline()

                if not line:
                    time.sleep(0.5)
                    continue

                try:

                    log_data = json.loads(line.strip())

                    temp = float(log_data.get("temperature", 0))
                    humid = float(log_data.get("humidity", 0))

                    # Baseline learning
                    update_baseline(temp, humid)

                    # Temperature and humidity detection
                    detect_anomalies(temp, humid)

                    # Motion detection
                    # Missing motion field will NOT reset the state
                    if "motion" in log_data:

                        motion = int(log_data["motion"])

                        if motion in (0, 1):
                            detect_motion(motion)
                        else:
                            print(
                                f"[!] Invalid motion value: {motion}"
                            )

                    # Signature-based detection
                    payload = log_data.get("payload", "")
                    message = log_data.get("message", "")

                    combined_text = f"{payload} {message}"

                    detect_signatures(combined_text)

                except (ValueError, TypeError, json.JSONDecodeError) as e:

                    print(f"[!] Error parsing log data: {e}")

    except FileNotFoundError:

        print(f"[!] Log file not found: {LOG_FILE}")
        print("[!] Start Flask app.py first to create the log file.")

    except KeyboardInterrupt:

        print("\n[+] IDS engine stopped.")


# ==================================================
# PROGRAM ENTRY POINT
# ==================================================

if __name__ == "__main__":

    monitor_logs()
