#pragma once
#include <WiFi.h>
#include <HTTPClient.h>

class TelemetryClient {
public:
    TelemetryClient(const char* ssid, const char* pass, const char* host, const char* uid);
    bool connectWifi();
    bool sendTelemetry(float temp, float dist, const char* errCode, const char* status);

private:
    const char* _ssid;
    const char* _password;
    const char* _host;
    const char* _nodeUid;
};