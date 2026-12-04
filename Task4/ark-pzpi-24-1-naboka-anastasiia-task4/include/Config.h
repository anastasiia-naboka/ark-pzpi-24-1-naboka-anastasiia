#pragma once
#include <Arduino.h>

namespace PinConfig {
    constexpr uint8_t LED_RED   = 25;
    constexpr uint8_t LED_GREEN = 26;
    constexpr uint8_t LED_BLUE  = 27;
    constexpr uint8_t TEMP_ADC  = 34;
    constexpr uint8_t TRIG      = 12;
    constexpr uint8_t ECHO      = 13;
}

enum class DeviceState {
    BOOT,
    SELF_TEST,
    ONLINE,
    FAULT
};

struct RobotProfile {
    char version[20];
    int maxSpeed;
    float tempLimit;
    float minDistance;
};