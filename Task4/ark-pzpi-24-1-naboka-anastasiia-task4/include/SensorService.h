#pragma once
#include "Config.h"

class SensorService {
public:
    void init();
    float readFilteredTemperature();
    float readDistanceCm();

private:
    const float _alpha = 0.25f;
    float _lastTempEma = 36.6f;
};