#pragma once
#include "Config.h"

class StatusIndicator {
public:
    void init();
    void setState(DeviceState state);

private:
    void setRgb(bool r, bool g, bool b);
};