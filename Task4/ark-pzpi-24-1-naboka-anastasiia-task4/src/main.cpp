#include <Arduino.h>
#include "Config.h"
#include "StatusIndicator.h"
#include "ConfigManager.h"
#include "SensorService.h"
#include "TelemetryClient.h"

StatusIndicator indicator;
ConfigManager configMgr;
SensorService sensors;
TelemetryClient telemetry(
    "Wokwi-GUEST",
    "",
    "https://tiring-ninth-arrange.ngrok-free.dev",
    "ROBOT-ESP32-01"
);

unsigned long lastSensorCheckMs = 0;
unsigned long lastTelemetryMs = 0;
bool wasInFault = false;

constexpr unsigned long SENSOR_INTERVAL_MS = 300;
constexpr unsigned long TELEMETRY_INTERVAL_MS = 5000;

void setup() {
    Serial.begin(115200);

    indicator.init();
    sensors.init();
    configMgr.init();

    indicator.setState(DeviceState::SELF_TEST);
    if (telemetry.connectWifi()) {
        Serial.println("[WiFi] Connected to Wokwi-GUEST");
        indicator.setState(DeviceState::ONLINE);
    } else {
        Serial.println("[WiFi] Connection failed");
    }
}

void loop() {
    unsigned long now = millis();
    if (now - lastSensorCheckMs < SENSOR_INTERVAL_MS) {
        return;
    }
    lastSensorCheckMs = now;

    // Опитування сенсорів із цифровою фільтрацією EMA
    float currentTemp = sensors.readFilteredTemperature();
    float currentDist = sensors.readDistanceCm();
    const RobotProfile& profile = configMgr.getActiveProfile();

    bool isFault = (currentTemp > profile.tempLimit || currentDist < profile.minDistance);

    Serial.printf("[Sensors] Temp(EMA): %.2f C (lim %.1f) | Dist: %.2f cm (min %.1f) | State: %s\n",
                  currentTemp, profile.tempLimit,
                  currentDist, profile.minDistance,
                  isFault ? "FAULT" : "ONLINE");

    // Миттєве оновлення RGB-індикатора та локальний відкат при аварії
    if (isFault) {
        indicator.setState(DeviceState::FAULT);
        if (!wasInFault) {
            configMgr.loadProfile(true); // Відкат на Golden Profile
        }
    } else {
        indicator.setState(DeviceState::ONLINE);
    }

    // Відправка телеметрії раз на 5 с або миттєво при переході у FAULT
    bool faultJustTriggered = (isFault && !wasInFault);
    if (faultJustTriggered || (now - lastTelemetryMs >= TELEMETRY_INTERVAL_MS)) {
        lastTelemetryMs = now;
        if (isFault) {
            telemetry.sendTelemetry(currentTemp, currentDist, "OVERHEAT_FAULT", "CRITICAL_TEMP");
        } else {
            telemetry.sendTelemetry(currentTemp, currentDist, "NONE", "OK");
        }
    }

    wasInFault = isFault;
}