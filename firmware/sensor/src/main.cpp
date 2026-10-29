#include <Arduino.h>
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <OneWire.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <Wire.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <esp_system.h>
#include <esp_timer.h>
#include <time.h>

#include "settings.h"

namespace {
constexpr uint8_t kSoilPin = 34; // ADC1: usable while Wi-Fi is enabled.
constexpr uint8_t kOneWirePin = 4;
constexpr uint8_t kSdaPin = 21;
constexpr uint8_t kSclPin = 22;
constexpr uint8_t kSht31Address = 0x44;
constexpr uint8_t kBh1750Address = 0x23;
constexpr size_t kQueueSize = 12; // 1 hour at the default sample interval, in RAM.
constexpr uint32_t kWifiTimeoutMs = 15000;
constexpr uint32_t kClockTimeoutMs = 10000;
constexpr uint32_t kHttpTimeoutMs = 6000;

OneWire oneWire(kOneWirePin);
char bootId[33] = {};
uint64_t sequence = 0;
uint64_t nextSampleMs = 0;
uint64_t nextSendMs = 0;
uint8_t retryExponent = 0;
String queue[kQueueSize];
size_t queueHead = 0;
size_t queueCount = 0;
bool networkEnabled = false;
bool useTls = true;
String baseUrl;

uint64_t uptimeMs() {
  // esp_timer is 64 bit; avoids Arduino millis() rollover after ~49 days.
  return static_cast<uint64_t>(esp_timer_get_time()) / 1000ULL;
}

bool safeNodeId(const char *id) {
  const size_t length = strlen(id);
  if (length == 0 || length > 48 || id[0] == '-') return false;
  for (size_t i = 0; i < length; ++i) {
    const char c = id[i];
    if (!((c >= 'a' && c <= 'z') ||
          (c >= '0' && c <= '9') || c == '-')) return false;
  }
  return true;
}

bool privateIpv4(const String &host) {
  IPAddress address;
  if (!address.fromString(host)) return false;
  return address[0] == 10 ||
         (address[0] == 172 && address[1] >= 16 && address[1] <= 31) ||
         (address[0] == 192 && address[1] == 168);
}

bool configureNetwork() {
  if (strlen(BIOPULSO_WIFI_SSID) == 0 ||
      strlen(BIOPULSO_NODE_TOKEN) < 32 || !safeNodeId(BIOPULSO_NODE_ID)) {
    return false;
  }
  const String token = BIOPULSO_NODE_TOKEN;
  if (token.indexOf('\r') >= 0 || token.indexOf('\n') >= 0) return false;
  baseUrl = BIOPULSO_SERVER_URL;
  while (baseUrl.endsWith("/")) baseUrl.remove(baseUrl.length() - 1);
  if (baseUrl.indexOf('\r') >= 0 || baseUrl.indexOf('\n') >= 0 ||
      baseUrl.indexOf('@') >= 0 || baseUrl.indexOf('?') >= 0 ||
      baseUrl.indexOf('#') >= 0) return false;
  useTls = baseUrl.startsWith("https://");
  if (!useTls && !baseUrl.startsWith("http://")) return false;
  const String authority = baseUrl.substring(useTls ? 8 : 7);
  if (authority.length() == 0 || authority.indexOf('/') >= 0) return false;
  if (useTls) {
    return String(BIOPULSO_ROOT_CA).indexOf("-----BEGIN CERTIFICATE-----") >= 0;
  }
  if (!BIOPULSO_ALLOW_LAN_HTTP) return false;
  const int colon = authority.indexOf(':');
  const String host = colon < 0 ? authority : authority.substring(0, colon);
  return privateIpv4(host);
}

bool calibrationValid() {
  const int dry = BIOPULSO_SOIL_DRY_RAW;
  const int wet = BIOPULSO_SOIL_WET_RAW;
  return strlen(BIOPULSO_CALIBRATION_ID) > 0 &&
         strlen(BIOPULSO_CALIBRATION_ID) <= 64 &&
         dry > 20 && dry < 4075 && wet > 20 && wet < 4075 &&
         dry - wet >= 100; // This capacitive probe decreases with moisture.
}

int readSoilRaw() {
  uint16_t values[21];
  analogRead(kSoilPin); // discard first conversion after channel selection
  for (auto &value : values) {
    value = analogRead(kSoilPin);
    delay(3);
  }
  std::sort(std::begin(values), std::end(values));
  const int median = values[10];
  // Bottom divider pulls a disconnected signal low. End-stop readings cannot be
  // trusted as soil measurements; expose null instead of a fabricated wet value.
  if (median <= 20 || median >= 4075 || values[18] - values[2] > 200) {
    Serial.println("sensor: soil ADC missing, saturated or unstable");
    return -1;
  }
  return median;
}

float moistureIndex(int raw) {
  if (raw < 0 || !calibrationValid()) return NAN;
  const float span = BIOPULSO_SOIL_DRY_RAW - BIOPULSO_SOIL_WET_RAW;
  const float index = 100.0f * (BIOPULSO_SOIL_DRY_RAW - raw) / span;
  // More than 20% beyond the calibration span needs inspection/recalibration.
  if (index < -20.0f || index > 120.0f) {
    Serial.println("sensor: soil reading outside calibration tolerance");
    return NAN;
  }
  return std::max(0.0f, std::min(100.0f, index));
}

float readSoilTemperature() {
  uint8_t address[8];
  oneWire.reset_search();
  if (!oneWire.search(address) || OneWire::crc8(address, 7) != address[7] ||
      address[0] != 0x28 || !oneWire.reset()) return NAN;
  oneWire.select(address);
  oneWire.write(0x4E); // volatile scratchpad only; no EEPROM wear
  oneWire.write(0);
  oneWire.write(0);
  oneWire.write(0x7F); // 12-bit resolution
  if (!oneWire.reset()) return NAN;
  oneWire.select(address);
  oneWire.write(0x44, 0); // externally powered 3-wire conversion
  const uint64_t deadline = uptimeMs() + 800;
  while (oneWire.read_bit() == 0) {
    if (uptimeMs() >= deadline) return NAN;
    delay(5);
  }
  if (!oneWire.reset()) return NAN;
  oneWire.select(address);
  oneWire.write(0xBE);
  uint8_t scratchpad[9];
  for (auto &byte : scratchpad) byte = oneWire.read();
  if (OneWire::crc8(scratchpad, 8) != scratchpad[8]) return NAN;
  const int16_t raw = static_cast<int16_t>(
      static_cast<uint16_t>(scratchpad[1]) << 8 | scratchpad[0]);
  const float temperature = raw / 16.0f;
  // 85 C is also the power-on sentinel. BioPulso's accepted soil range excludes it.
  if (temperature < -40.0f || temperature > 80.0f) return NAN;
  return temperature;
}

uint8_t shtCrc(const uint8_t *data, size_t length) {
  uint8_t crc = 0xFF;
  for (size_t i = 0; i < length; ++i) {
    crc ^= data[i];
    for (uint8_t bit = 0; bit < 8; ++bit) {
      crc = (crc & 0x80) ? static_cast<uint8_t>((crc << 1) ^ 0x31)
                         : static_cast<uint8_t>(crc << 1);
    }
  }
  return crc;
}

void readAir(float &temperature, float &humidity) {
  temperature = humidity = NAN;
  if (!BIOPULSO_ENABLE_SHT31) return;
  Wire.beginTransmission(kSht31Address);
  Wire.write(0x24); // high repeatability single shot, no clock stretching
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) return;
  delay(20);
  if (Wire.requestFrom(kSht31Address, static_cast<uint8_t>(6)) != 6) return;
  uint8_t bytes[6];
  for (auto &byte : bytes) byte = Wire.read();
  if (shtCrc(bytes, 2) != bytes[2] || shtCrc(bytes + 3, 2) != bytes[5]) return;
  const uint16_t rawT = (static_cast<uint16_t>(bytes[0]) << 8) | bytes[1];
  const uint16_t rawH = (static_cast<uint16_t>(bytes[3]) << 8) | bytes[4];
  const float t = -45.0f + 175.0f * rawT / 65535.0f;
  const float h = 100.0f * rawH / 65535.0f;
  if (t < -40.0f || t > 85.0f || h < 0.0f || h > 100.0f) return;
  temperature = t;
  humidity = h;
}

bool lightCommand(uint8_t command) {
  Wire.beginTransmission(kBh1750Address);
  Wire.write(command);
  return Wire.endTransmission() == 0;
}

float readIlluminance() {
  if (!BIOPULSO_ENABLE_BH1750) return NAN;
  // Restore standard MTreg=69; raw/1.2 is valid only with that integration time.
  if (!lightCommand(0x01) || !lightCommand(0x42) ||
      !lightCommand(0x65) || !lightCommand(0x20)) return NAN;
  delay(180); // datasheet maximum high-resolution integration time
  if (Wire.requestFrom(kBh1750Address, static_cast<uint8_t>(2)) != 2) return NAN;
  const uint16_t raw = (static_cast<uint16_t>(Wire.read()) << 8) | Wire.read();
  if (raw >= 65534) return NAN; // sunlight may exceed this configuration's range
  return raw / 1.2f;
}

void setFinite(JsonDocument &document, const char *key, float value) {
  if (std::isfinite(value)) document[key] = value;
  else document[key] = nullptr;
}

String samplePayload() {
  const uint64_t sampleTime = uptimeMs();
  const int raw = readSoilRaw();
  float airTemperature, airHumidity;
  readAir(airTemperature, airHumidity);
  JsonDocument document;
  document["schema_version"] = 1;
  document["node_id"] = BIOPULSO_NODE_ID;
  document["boot_id"] = bootId;
  document["sequence"] = sequence++;
  document["uptime_ms"] = sampleTime;
  const time_t observed = time(nullptr);
  if (observed >= 1704067200) {
    struct tm utc;
    gmtime_r(&observed, &utc);
    char timestamp[25];
    strftime(timestamp, sizeof(timestamp), "%Y-%m-%dT%H:%M:%SZ", &utc);
    document["observed_at"] = timestamp;
  } else document["observed_at"] = nullptr;
  if (raw < 0) document["soil_raw"] = nullptr;
  else document["soil_raw"] = raw;
  setFinite(document, "soil_moisture_pct", moistureIndex(raw));
  setFinite(document, "soil_temp_c", readSoilTemperature());
  setFinite(document, "air_temp_c", airTemperature);
  setFinite(document, "air_humidity_pct", airHumidity);
  setFinite(document, "illuminance_lux", readIlluminance());
  if (WiFi.status() == WL_CONNECTED) document["rssi_dbm"] = WiFi.RSSI();
  else document["rssi_dbm"] = nullptr;
  if (calibrationValid()) document["calibration_id"] = BIOPULSO_CALIBRATION_ID;
  else document["calibration_id"] = nullptr;
  String payload;
  serializeJson(document, payload);
  return payload;
}

void enqueue(const String &payload) {
  if (queueCount == kQueueSize) {
    Serial.println("queue: full; oldest unsent reading discarded");
    queue[queueHead] = String();
    queueHead = (queueHead + 1) % kQueueSize;
    --queueCount;
  }
  queue[(queueHead + queueCount) % kQueueSize] = payload;
  ++queueCount;
}

void popQueue() {
  queue[queueHead] = String();
  queueHead = (queueHead + 1) % kQueueSize;
  --queueCount;
  retryExponent = 0;
  nextSendMs = uptimeMs() + 250;
}

bool connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return true;
  WiFi.disconnect(false, false);
  WiFi.begin(BIOPULSO_WIFI_SSID, BIOPULSO_WIFI_PASSWORD);
  const uint64_t deadline = uptimeMs() + kWifiTimeoutMs;
  while (WiFi.status() != WL_CONNECTED && uptimeMs() < deadline) delay(100);
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("network: Wi-Fi timeout; keeping unsent readings in RAM");
    return false;
  }
  return true;
}

bool syncClockForTls() {
  if (time(nullptr) >= 1704067200) return true;
  configTime(0, 0, BIOPULSO_NTP_SERVER);
  const uint64_t deadline = uptimeMs() + kClockTimeoutMs;
  while (time(nullptr) < 1704067200 && uptimeMs() < deadline) delay(100);
  return time(nullptr) >= 1704067200;
}

int postReading(const String &payload) {
  HTTPClient http;
  WiFiClient plainClient;
  WiFiClientSecure secureClient;
  http.setConnectTimeout(kHttpTimeoutMs);
  http.setTimeout(kHttpTimeoutMs);
  http.setFollowRedirects(HTTPC_DISABLE_FOLLOW_REDIRECTS);
  const String endpoint = baseUrl + "/api/v1/readings";
  bool opened;
  if (useTls) {
    if (!syncClockForTls()) {
      Serial.println("network: no clock for certificate validation; upload skipped");
      return -1;
    }
    secureClient.setCACert(BIOPULSO_ROOT_CA);
    secureClient.setHandshakeTimeout(8);
    opened = http.begin(secureClient, endpoint);
  } else {
    opened = http.begin(plainClient, endpoint);
  }
  if (!opened) return -1;
  http.addHeader("Content-Type", "application/json");
  http.addHeader("Authorization", String("Bearer ") + BIOPULSO_NODE_TOKEN);
  const int status = http.POST(payload);
  http.end();
  return status;
}

void scheduleRetry() {
  const uint32_t baseDelay = 5000UL << std::min<uint8_t>(retryExponent, 4);
  nextSendMs = uptimeMs() + baseDelay + esp_random() % 2000;
  if (retryExponent < 4) ++retryExponent;
}

void sendQueued() {
  if (!networkEnabled || queueCount == 0 || uptimeMs() < nextSendMs) return;
  if (!connectWifi()) {
    scheduleRetry();
    return;
  }
  const int status = postReading(queue[queueHead]);
  if (status == 200 || status == 201) {
    Serial.println("upload: accepted");
    popQueue();
  } else if (status >= 400 && status < 500 && status != 408 && status != 429) {
    Serial.printf("upload: permanent HTTP %d; reading discarded, inspect configuration\n", status);
    popQueue();
    nextSendMs = uptimeMs() + 60000;
  } else {
    Serial.printf("upload: HTTP/transport status %d; retrying identical payload\n", status);
    scheduleRetry();
  }
}
} // namespace

void setup() {
  Serial.begin(115200);
  delay(250);
  Serial.println("BioPulso sensor 0.1.0 / USB power baseline");
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA); // also enables hardware entropy source for boot ID
  WiFi.setAutoReconnect(false);
  uint8_t randomBytes[16];
  esp_fill_random(randomBytes, sizeof(randomBytes));
  for (size_t i = 0; i < sizeof(randomBytes); ++i) {
    snprintf(bootId + 2 * i, 3, "%02x", randomBytes[i]);
  }
  pinMode(kSoilPin, INPUT);
  analogReadResolution(12);
  analogSetPinAttenuation(kSoilPin, ADC_11db);
  Wire.begin(kSdaPin, kSclPin, 100000);
  Wire.setTimeOut(50);
  networkEnabled = configureNetwork();
  if (!networkEnabled) {
    Serial.println("network: disabled; missing/invalid configuration (serial-only mode)");
  } else if (!useTls) {
    Serial.println("network: explicit LAN HTTP bench mode; token is not encrypted");
  }
  Serial.println(calibrationValid() ? "soil: calibration configured" :
                                    "soil: uncalibrated; humidity index will be null");
  delay(1000); // initial power stabilization; validate settling time on real hardware
}

void loop() {
  const uint64_t now = uptimeMs();
  if (now >= nextSampleMs) {
    nextSampleMs = now + BIOPULSO_SAMPLE_INTERVAL_MS;
    const String payload = samplePayload();
    Serial.println(payload); // no tokens, passwords or CA material in diagnostics
    if (networkEnabled) enqueue(payload);
  }
  sendQueued();
  delay(20);
}
