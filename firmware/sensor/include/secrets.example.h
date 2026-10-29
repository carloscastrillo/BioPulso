#pragma once
// Copy to secrets.h, ignored by Git. Never publish real passwords or tokens.
// Empty values deliberately prevent outbound network activity.
#define BIOPULSO_WIFI_SSID ""
#define BIOPULSO_WIFI_PASSWORD ""
#define BIOPULSO_NODE_ID ""
#define BIOPULSO_NODE_TOKEN ""
#define BIOPULSO_SERVER_URL ""  // e.g. https://biopulso.example.net (no path)

// PEM root CA that signed the server certificate. Hostname verification stays on.
#define BIOPULSO_ROOT_CA R"PEM()PEM"
#define BIOPULSO_NTP_SERVER "pool.ntp.org" // can be a trusted local NTP server

// Bench only: accepts HTTP exclusively to a literal RFC1918 private IPv4 address.
// HTTP exposes the node token to anyone who can observe that LAN traffic.
#define BIOPULSO_ALLOW_LAN_HTTP false

// Obtain BOTH readings on this exact assembled circuit and substrate first.
// -1 and empty ID mean uncalibrated; there is no invented default calibration.
#define BIOPULSO_SOIL_DRY_RAW -1
#define BIOPULSO_SOIL_WET_RAW -1
#define BIOPULSO_CALIBRATION_ID ""

#define BIOPULSO_ENABLE_SHT31 false
#define BIOPULSO_ENABLE_BH1750 false
#define BIOPULSO_SAMPLE_INTERVAL_MS 300000ULL
