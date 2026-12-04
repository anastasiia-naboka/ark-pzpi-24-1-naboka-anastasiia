#pragma once
#include <Preferences.h>
#include "Config.h"

class ConfigManager {
public:
    void init();
    void loadProfile(bool useGoldenFallback);
    bool verifySha256(const char* payload, const char* expectedHash);
    const RobotProfile& getActiveProfile() const;

private:
    Preferences _prefs;
    RobotProfile _activeProfile{};
};