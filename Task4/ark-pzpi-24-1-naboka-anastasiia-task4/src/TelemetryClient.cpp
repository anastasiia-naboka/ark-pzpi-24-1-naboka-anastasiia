#include "TelemetryClient.h"

TelemetryClient::TelemetryClient(const char* ssid, const char* pass, const char* host, const char* uid)
    : _ssid(ssid), _password(pass), _host(host), _nodeUid(uid) {}

bool TelemetryClient::connectWifi() {
    WiFi.mode(WIFI_STA);
    WiFi.begin(_ssid, _password);
    uint8_t attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
        delay(500);
        attempts++;
    }
    return (WiFi.status() == WL_CONNECTED);
}

bool TelemetryClient::sendTelemetry(float temp, float dist, const char* errCode, const char* status) {
    if (WiFi.status() != WL_CONNECTED) return false;

    HTTPClient http;
    String url = String(_host) + "/api/v1/telemetry";
    http.begin(url);
    http.addHeader("Content-Type", "application/json");

    String payload = "{";
    payload += "\"node_uid\":\"" + String(_nodeUid) + "\",";
    payload += "\"temperature\":" + String(temp, 2) + ",";
    payload += "\"distance\":" + String(dist, 2) + ",";
    payload += "\"error_code\":\"" + String(errCode) + "\",";
    payload += "\"status\":\"" + String(status) + "\"";
    payload += "}";

    int code = http.POST(payload);
    http.end();
    return (code == 200);
}