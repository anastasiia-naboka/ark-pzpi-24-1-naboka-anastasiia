#include "StatusIndicator.h"

void StatusIndicator::init() {
    pinMode(PinConfig::LED_RED, OUTPUT);
    pinMode(PinConfig::LED_GREEN, OUTPUT);
    pinMode(PinConfig::LED_BLUE, OUTPUT);
    setState(DeviceState::BOOT);
}

void StatusIndicator::setState(DeviceState state) {
    switch (state) {
        case DeviceState::BOOT:      setRgb(false, false, true); break;  // Синій
        case DeviceState::SELF_TEST: setRgb(true, true, false);  break;  // Жовтий
        case DeviceState::ONLINE:    setRgb(false, true, false); break;  // Зелений
        case DeviceState::FAULT:     setRgb(true, false, false); break;  // Червоний
    }
}

void StatusIndicator::setRgb(bool r, bool g, bool b) {
    digitalWrite(PinConfig::LED_RED, r ? HIGH : LOW);
    digitalWrite(PinConfig::LED_GREEN, g ? HIGH : LOW);
    digitalWrite(PinConfig::LED_BLUE, b ? HIGH : LOW);
}