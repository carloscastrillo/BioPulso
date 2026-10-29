#pragma once

// A missing secrets.h produces a safe, serial-only build for CI and bench work.
#if __has_include("secrets.h")
#include "secrets.h"
#endif

#ifndef BIOPULSO_WIFI_SSID
#define BIOPULSO_WIFI_SSID ""
#endif
#ifndef BIOPULSO_WIFI_PASSWORD
#define BIOPULSO_WIFI_PASSWORD ""
#endif
#ifndef BIOPULSO_NODE_ID
#define BIOPULSO_NODE_ID ""
#endif
#ifndef BIOPULSO_NODE_TOKEN
#define BIOPULSO_NODE_TOKEN ""
#endif
#ifndef BIOPULSO_SERVER_URL
#define BIOPULSO_SERVER_URL ""
#endif
#ifndef BIOPULSO_ROOT_CA
#define BIOPULSO_ROOT_CA ""
#endif
#ifndef BIOPULSO_ALLOW_LAN_HTTP
#define BIOPULSO_ALLOW_LAN_HTTP false
#endif
#ifndef BIOPULSO_NTP_SERVER
#define BIOPULSO_NTP_SERVER "pool.ntp.org"
#endif
#ifndef BIOPULSO_SOIL_DRY_RAW
#define BIOPULSO_SOIL_DRY_RAW -1
#endif
#ifndef BIOPULSO_SOIL_WET_RAW
#define BIOPULSO_SOIL_WET_RAW -1
#endif
#ifndef BIOPULSO_CALIBRATION_ID
#define BIOPULSO_CALIBRATION_ID ""
#endif
#ifndef BIOPULSO_ENABLE_SHT31
#define BIOPULSO_ENABLE_SHT31 false
#endif
#ifndef BIOPULSO_ENABLE_BH1750
#define BIOPULSO_ENABLE_BH1750 false
#endif
#ifndef BIOPULSO_SAMPLE_INTERVAL_MS
#define BIOPULSO_SAMPLE_INTERVAL_MS 300000ULL
#endif

static_assert(BIOPULSO_SAMPLE_INTERVAL_MS >= 5000ULL,
              "Sample interval must be at least 5 seconds");
