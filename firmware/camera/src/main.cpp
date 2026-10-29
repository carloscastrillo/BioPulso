#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <esp_camera.h>
#include <esp_sleep.h>
#include <time.h>

#if __has_include("config.local.h")
#include "config.local.h"
#else
#include "config.example.h"
#endif

static_assert(CAPTURE_HOUR_UTC >= 0 && CAPTURE_HOUR_UTC <= 23, "Capture hour must be 0..23 UTC");
static_assert(RETRY_SECONDS >= 60, "Retries must be at least one minute apart");

RTC_DATA_ATTR int64_t last_success_day = -1;
RTC_DATA_ATTR bool first_boot = true;

static void sleepFor(uint64_t seconds) {
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  Serial.printf("Sleep for %llu seconds\n", static_cast<unsigned long long>(seconds));
  Serial.flush();
  esp_sleep_enable_timer_wakeup(seconds * 1000000ULL);
  esp_deep_sleep_start();
}

static bool configurationValid() {
  if (!BIOPULSO_CONFIGURED || strlen(WIFI_SSID) == 0 || strlen(NODE_TOKEN) < 32) return false;
  if (strlen(NODE_ID) == 0 || strlen(NODE_ID) > 48 || NODE_ID[0] == '-') return false;
  for (const char *p = NODE_ID; *p; ++p) {
    if (!((*p >= 'a' && *p <= 'z') || (*p >= '0' && *p <= '9') || *p == '-')) return false;
  }
  const String base(API_BASE_URL);
  if (base.indexOf('@') >= 0 || base.indexOf('?') >= 0 || base.indexOf('#') >= 0 ||
      base.indexOf('\r') >= 0 || base.indexOf('\n') >= 0 ||
      String(NODE_TOKEN).indexOf('\r') >= 0 || String(NODE_TOKEN).indexOf('\n') >= 0) return false;
  const bool tls = base.startsWith("https://");
  if (!tls && !base.startsWith("http://")) return false;
  String authority = base.substring(tls ? 8 : 7);
  while (authority.endsWith("/")) authority.remove(authority.length() - 1);
  if (authority.length() == 0 || authority.indexOf('/') >= 0) return false;
  if (tls) return String(SERVER_ROOT_CA).indexOf("-----BEGIN CERTIFICATE-----") >= 0;
  if (!ALLOW_INSECURE_BENCH_HTTP) return false;
  const int colon = authority.indexOf(':');
  IPAddress host;
  if (!host.fromString(colon < 0 ? authority : authority.substring(0, colon))) return false;
  return host[0] == 10 || (host[0] == 172 && host[1] >= 16 && host[1] <= 31) ||
         (host[0] == 192 && host[1] == 168);
}

static bool connectWifiAndClock() {
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  const uint32_t started = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - started < 20000) delay(200);
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Wi-Fi unavailable; retry later");
    return false;
  }
  configTime(0, 0, "pool.ntp.org", "time.cloudflare.com");
  struct tm utc;
  if (!getLocalTime(&utc, 15000) || utc.tm_year < 125) {
    Serial.println("Valid UTC time unavailable; skip upload");
    return false;
  }
  return true;
}

static uint64_t secondsUntilNextCapture(time_t now) {
  const int64_t today = static_cast<int64_t>(now) / 86400;
  int64_t target = today * 86400 + CAPTURE_HOUR_UTC * 3600;
  if (target <= static_cast<int64_t>(now) || last_success_day == today) target += 86400;
  return static_cast<uint64_t>(target - static_cast<int64_t>(now));
}

static bool startCamera() {
  // Official AI Thinker pin mapping; do not attach soil sensors to these pins.
  camera_config_t config = {};
  config.pin_pwdn = 32;
  config.pin_reset = -1;
  config.pin_xclk = 0;
  config.pin_sccb_sda = 26;
  config.pin_sccb_scl = 27;
  config.pin_d0 = 5;
  config.pin_d1 = 18;
  config.pin_d2 = 19;
  config.pin_d3 = 21;
  config.pin_d4 = 36;
  config.pin_d5 = 39;
  config.pin_d6 = 34;
  config.pin_d7 = 35;
  config.pin_vsync = 25;
  config.pin_href = 23;
  config.pin_pclk = 22;
  config.xclk_freq_hz = 20000000;
  config.ledc_timer = LEDC_TIMER_0;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = FRAMESIZE_SVGA;
  config.jpeg_quality = 10;
  config.fb_count = 1;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  if (!psramFound()) {
    Serial.println("PSRAM not found; skip capture");
    return false;
  }
  const esp_err_t result = esp_camera_init(&config);
  if (result != ESP_OK) {
    Serial.printf("Camera initialization failed: 0x%x\n", result);
    return false;
  }
  // Give automatic exposure time to settle. Never illuminate with the flash LED.
  for (int i = 0; i < 8; ++i) {
    camera_fb_t *warmup = esp_camera_fb_get();
    if (warmup) esp_camera_fb_return(warmup);
    delay(150);
  }
  return true;
}

static int postFrame(WiFiClient &client, const String &url, camera_fb_t *frame) {
  HTTPClient request;
  request.setConnectTimeout(10000);
  request.setTimeout(20000);
  if (!request.begin(client, url)) return -1;
  request.addHeader("Content-Type", "image/jpeg");
  request.addHeader("Authorization", String("Bearer ") + NODE_TOKEN);
  const int code = request.POST(frame->buf, frame->len);
  request.end();
  return code;
}

static bool captureAndUpload() {
  if (!startCamera()) return false;
  camera_fb_t *frame = esp_camera_fb_get();
  if (frame == nullptr || frame->format != PIXFORMAT_JPEG || frame->len == 0 || frame->len > 2 * 1024 * 1024) {
    Serial.println("Missing or oversized JPEG frame");
    if (frame) esp_camera_fb_return(frame);
    esp_camera_deinit();
    return false;
  }
  String base(API_BASE_URL);
  while (base.endsWith("/")) base.remove(base.length() - 1);
  const String url = base + "/api/v1/nodes/" + NODE_ID + "/trap/image";
  int code = -1;
  if (base.startsWith("https://")) {
    WiFiClientSecure secure;
    secure.setCACert(SERVER_ROOT_CA);
    secure.setHandshakeTimeout(15);
    code = postFrame(secure, url, frame);
  } else if (ALLOW_INSECURE_BENCH_HTTP) {
    Serial.println("WARNING: bench HTTP enabled, token travels unencrypted on LAN");
    WiFiClient bench;
    code = postFrame(bench, url, frame);
  }
  // Do not print server bodies, credentials, or tokens.
  Serial.printf("Image upload status: %d; JPEG bytes: %u\n", code, static_cast<unsigned>(frame->len));
  esp_camera_fb_return(frame);
  esp_camera_deinit();
  return code >= 200 && code < 300;
}

void setup() {
  Serial.begin(115200);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);
  if (!configurationValid()) {
    Serial.println("BioPulso camera is unconfigured. Fill include/config.local.h before flashing.");
    sleepFor(3600);
  }
  if (!connectWifiAndClock()) sleepFor(RETRY_SECONDS);
  time_t now = time(nullptr);
  const int64_t today = static_cast<int64_t>(now) / 86400;
  struct tm utc;
  gmtime_r(&now, &utc);
  const bool firstCapture = first_boot && CAPTURE_ON_FIRST_BOOT;
  first_boot = false;
  if (!firstCapture && (last_success_day == today || utc.tm_hour < CAPTURE_HOUR_UTC)) {
    sleepFor(secondsUntilNextCapture(now));
  }
  if (!captureAndUpload()) sleepFor(RETRY_SECONDS);
  last_success_day = today;
  sleepFor(secondsUntilNextCapture(time(nullptr)));
}

void loop() {}
