#include "ConfigManager.h"
#include "Sha256.h"
#include <string.h>

void ConfigManager::init() {
    _prefs.begin("robot_cfg", false);
    if (!_prefs.isKey("golden_init")) {
        _prefs.putString("gold_ver", "v1.0.0-gold");
        _prefs.putInt("gold_spd", 80);
        _prefs.putFloat("gold_tlim", 70.0f);
        _prefs.putFloat("gold_mdist", 10.0f);
        _prefs.putBool("golden_init", true);
    }
    _prefs.end();
    loadProfile(false);
}

void ConfigManager::loadProfile(bool useGoldenFallback) {
    _prefs.begin("robot_cfg", true);
    if (!useGoldenFallback && _prefs.isKey("act_ver")) {
        String ver = _prefs.getString("act_ver", "v1.0.0");
        ver.toCharArray(_activeProfile.version, sizeof(_activeProfile.version));
        _activeProfile.maxSpeed = _prefs.getInt("act_spd", 100);
        _activeProfile.tempLimit = _prefs.getFloat("act_tlim", 75.0f);
        _activeProfile.minDistance = _prefs.getFloat("act_mdist", 5.0f);
    } else {
        String ver = _prefs.getString("gold_ver", "v1.0.0-gold");
        ver.toCharArray(_activeProfile.version, sizeof(_activeProfile.version));
        _activeProfile.maxSpeed = _prefs.getInt("gold_spd", 80);
        _activeProfile.tempLimit = _prefs.getFloat("gold_tlim", 70.0f);
        _activeProfile.minDistance = _prefs.getFloat("gold_mdist", 10.0f);
    }
    _prefs.end();
}

bool ConfigManager::verifySha256(const char* payload, const char* expectedHash) {
    char actualHash[65];
    Sha256::computeHex(payload, actualHash);
    return (strcmp(actualHash, expectedHash) == 0);
}

const RobotProfile& ConfigManager::getActiveProfile() const {
    return _activeProfile;
}