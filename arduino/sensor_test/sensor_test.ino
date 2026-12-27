
#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiUdp.h>
#include <NTPClient.h>
#include <DHT.h>
#include "config.h"

#define DHTPIN D4
#define DHTTYPE DHT11
#define PIRPIN D1

// === FLASK SERVER ===
const char* serverUrl =
    "http://YOUR_PC_IP:5000/sensordata";

// === SENSOR SETUP ===
DHT dht(DHTPIN, DHTTYPE);

// === TIME CLIENT (IST) ===
WiFiUDP ntpUDP;

NTPClient timeClient(
    ntpUDP,
    "pool.ntp.org",
    19800,
    60000
);

// === WIFI CONNECTION ===
void connectToWiFi() {

    WiFi.begin(ssid, password);

    Serial.print("Connecting to WiFi");

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }

    Serial.println("\nWiFi Connected!");

    Serial.print("ESP8266 IP: ");
    Serial.println(WiFi.localIP());
}

// === SETUP ===
void setup() {

    Serial.begin(115200);

    dht.begin();

    pinMode(PIRPIN, INPUT);

    connectToWiFi();

    timeClient.begin();

    timeClient.update();

    Serial.println("IoT IDS Sensor System Started");

    Serial.println("DHT11 Temperature Sensor Ready");
    Serial.println("PIR Motion Sensor Ready");
}

// === MAIN LOOP ===
void loop() {

    // Check WiFi connection
    if (WiFi.status() != WL_CONNECTED) {

        Serial.println("WiFi disconnected!");

        connectToWiFi();
    }

    timeClient.update();

    // Read DHT11
    float temperature = dht.readTemperature();

    float humidity = dht.readHumidity();

    // Read PIR motion sensor
    int motion = digitalRead(PIRPIN);

    // Validate DHT readings
    if (isnan(temperature) || isnan(humidity)) {

        Serial.println("Failed to read DHT11 sensor!");

        delay(5000);

        return;
    }

    // Get timestamp
    String isoTime = String(timeClient.getEpochTime());

    // Create JSON data
    String json = "{";

    json += "\"temperature\":" + String(temperature, 1) + ",";

    json += "\"humidity\":" + String(humidity, 1) + ",";

    json += "\"motion\":" + String(motion) + ",";

    json += "\"ip\":\"" + WiFi.localIP().toString() + "\",";

    json += "\"protocol\":\"HTTP\",";

    json += "\"port\":5000,";

    json += "\"timestamp\":\"" + isoTime + "\"";

    json += "}";

    // Display sensor readings
    Serial.println("\n========== SENSOR READINGS ==========");

    Serial.print("Temperature: ");
    Serial.print(temperature);
    Serial.println(" C");

    Serial.print("Humidity: ");
    Serial.print(humidity);
    Serial.println(" %");

    Serial.print("Motion: ");

    if (motion == HIGH) {
        Serial.println("DETECTED");
    }
    else {
        Serial.println("NOT DETECTED");
    }

    // Send data to Flask
    Serial.println("\nSending data to Flask...");

    WiFiClient client;

    HTTPClient http;

    http.setTimeout(5000);

    if (http.begin(client, serverUrl)) {

        http.addHeader(
            "Content-Type",
            "application/json"
        );

        int httpCode = http.POST(json);

        if (httpCode > 0) {

            Serial.print("HTTP Response Code: ");
            Serial.println(httpCode);

            Serial.println("Server Response:");

            Serial.println(http.getString());

        }
        else {

            Serial.print("HTTP POST Failed: ");

            Serial.println(http.errorToString(httpCode));
        }

        http.end();

    }
    else {

        Serial.println("Unable to connect to Flask server!");
    }

    Serial.println("=====================================");

    delay(5000);
}
