#include "SensorService.h"
#include <math.h>

void SensorService::init() {
    pinMode(PinConfig::TRIG, OUTPUT);
    pinMode(PinConfig::ECHO, INPUT);
}

float SensorService::readFilteredTemperature() {
    const float BETA = 3950.0f;
    int rawAdc = analogRead(PinConfig::TEMP_ADC);
    if (rawAdc <= 0) rawAdc = 1;
    if (rawAdc >= 4095) rawAdc = 4094;

    float rawTemp = 1.0f / (log(1.0f / (4095.0f / static_cast<float>(rawAdc) - 1.0f)) / BETA + 1.0f / 298.15f) - 273.15f;
    _lastTempEma = (_alpha * rawTemp) + ((1.0f - _alpha) * _lastTempEma);
    return _lastTempEma;
}

float SensorService::readDistanceCm() {
    digitalWrite(PinConfig::TRIG, LOW);
    delayMicroseconds(2);
    digitalWrite(PinConfig::TRIG, HIGH);
    delayMicroseconds(10);
    digitalWrite(PinConfig::TRIG, LOW);

    long durationUs = pulseIn(PinConfig::ECHO, HIGH, 30000);
    if (durationUs == 0) return 999.0f;
    return static_cast<float>(durationUs) * 0.01715f;
}