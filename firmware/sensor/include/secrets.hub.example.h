#pragma once
// Copy as secrets.h. Never commit real credentials. The empty tokens disable Wi-Fi uploads.
#define BIOPULSO_WIFI_SSID ""
#define BIOPULSO_WIFI_PASSWORD ""
#define BIOPULSO_SERVER_URL ""
#define BIOPULSO_ROOT_CA R"PEM()PEM"
#define BIOPULSO_NTP_SERVER "pool.ntp.org"
#define BIOPULSO_ALLOW_LAN_HTTP false
#define BIOPULSO_ENABLE_SHT31 false
#define BIOPULSO_ENABLE_BH1750 false
#define BIOPULSO_SAMPLE_INTERVAL_MS 300000ULL

// ADC1, 1-Wire, logical node ID, its own token, dry raw, wet raw, calibration ID.
// Create four sensor nodes in the panel and assign their tokens here.
// You can remove rows for a two/three-plant hub. Never share a temperature probe.
#define BIOPULSO_HUB_POINTS { \
  {34, 4,  "planta-01", "", -1, -1, ""}, \
  {35, 16, "planta-02", "", -1, -1, ""}, \
  {32, 17, "planta-03", "", -1, -1, ""}, \
  {33, 25, "planta-04", "", -1, -1, ""} \
}
