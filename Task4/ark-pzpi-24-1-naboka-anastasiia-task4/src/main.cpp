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
    "NURE_Robotics_Lab",
    "LabPassword2026",
    "http://localhost:8000/api/v1/telemetry",
    "ROBOT-ESP32-01"
);

void setup() {
    Serial.begin(115200);

    indicator.init();
    sensors.init();
    configMgr.init();

    if (telemetry.connectWifi()) {
        indicator.setState(DeviceState::ONLINE);
    }
}

void loop() {
    // 1. Опитування сенсорів із цифровою фільтрацією
    float currentTemp = sensors.readFilteredTemperature();
    float currentDist = sensors.readDistanceCm();
    const RobotProfile& profile = configMgr.getActiveProfile();

    // 2. Виконання циклу самотестування (Self-Test)
    indicator.setState(DeviceState::SELF_TEST);
    delay(400);

    if (currentTemp > profile.tempLimit || currentDist < profile.minDistance) {
        // Аварійний відкат у разі порушення інваріантів
        indicator.setState(DeviceState::FAULT);
        configMgr.loadProfile(true); // Завантаження Golden слота
        telemetry.sendTelemetry(currentTemp, currentDist, "OVERHEAT_FAULT", "CRITICAL_TEMP");
        delay(10000);
        return;
    }

    // 3. Штатна передача телеметрії
    indicator.setState(DeviceState::ONLINE);
    telemetry.sendTelemetry(currentTemp, currentDist, "NONE", "OK");

    delay(5000);
}