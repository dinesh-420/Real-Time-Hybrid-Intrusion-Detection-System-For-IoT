# Real-Time Hybrid Intrusion Detection Using IoT

## Project Overview

This project implements an IoT-based hybrid intrusion detection system that combines signature-based detection and anomaly-based detection to monitor sensor data and identify suspicious activities.

The system uses an ESP8266 microcontroller to collect environmental data and transmit it to a Python Flask server for monitoring and analysis.

## Key Features

- Real-time temperature and humidity monitoring using DHT11.
- Motion detection using a PIR sensor.
- Signature-based detection using predefined suspicious-pattern matching.
- Anomaly-based detection using statistical thresholds.
- Web-based monitoring dashboard.
- Threat summary visualization using Chart.js.
- Telegram notifications for detected alerts.
- Automatic sensor data and alert logging.

## System Architecture

1. ESP8266 collects sensor readings.
2. Sensor data is transmitted to the Flask server through HTTP POST requests.
3. The Python IDS engine analyses incoming data.
4. Signature-based and anomaly-based detection identify suspicious conditions.
5. Alerts are recorded and Telegram notifications are sent.
6. The web dashboard displays alerts, sensor logs and threat summaries.

## Technologies Used

- **Hardware:** ESP8266, DHT11, PIR sensor
- **Programming:** Python, Arduino C++
- **Backend:** Flask
- **Frontend:** HTML, CSS, Bootstrap, JavaScript
- **Visualization:** Chart.js
- **Notifications:** Telegram Bot API
- **Data Storage:** Log files

## Project Structure

```text
Real-Time-Hybrid-Intrusion-Detection/
│
├── app.py
├── ids_engine.py
├── telegram_alert.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── arduino/
│   └── sensor_test/
│       ├── sensor_test.ino
│       └── config.example.h
│
├── templates/
│   └── dashboard.html
│
└── static/
    └── js/
        └── chart-handler.js
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_REPOSITORY_NAME
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Telegram credentials

Set the `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` environment variables locally.

Never commit real credentials to GitHub.

### 4. Configure the ESP8266

Copy `config.example.h` as `config.h` and enter your Wi-Fi credentials locally.

Update the Flask server URL in `sensor_test.ino` with your computer's local IP address.

### 5. Run the application

Start the Flask application:

```bash
python app.py
```

Open the dashboard in your browser:

```text
http://localhost:5000
```

## Detection Methods

### Signature-Based Detection

Uses predefined patterns to identify suspicious strings and known attack indicators in incoming data.

### Anomaly-Based Detection

Uses statistical thresholds learned from initial sensor readings to identify unusual temperature and humidity values.

## Limitations

- Detection is based on incoming sensor data and text-pattern matching; it does not perform live network packet inspection.
- The current implementation is intended for controlled local demonstrations.
- HTTP communication is not encrypted or authenticated.
- Detection accuracy depends on the configured signatures and baseline thresholds.

## Future Improvements

- Secure communication between IoT devices and the server.
- Authentication and authorization for dashboard endpoints.
- Improved detection techniques and evaluation.
- Cloud deployment and remote monitoring.

## Author

**Dinesh S**

B.E. Electronics and Communication Engineering
