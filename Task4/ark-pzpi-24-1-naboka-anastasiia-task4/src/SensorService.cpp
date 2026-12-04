#include "SensorService.h"

void SensorService::init() {
    pinMode(PinConfig::TRIG, OUTPUT);
    pinMode(PinConfig::ECHO, INPUT);
}

float SensorService::readFilteredTemperature() {
    int rawAdc = analogRead(PinConfig::TEMP_ADC);
    float rawTemp = static_cast<float>(rawAdc) * 0.0244f;
    // Цифровий фільтр EMA: EMA_t = alpha * X_t + (1 - alpha) * EMA_{t-1}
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