#pragma once

// Copy this file to config.local.h (ignored by Git), then fill locally.
// This example deliberately compiles into a dormant, unconfigured device.
constexpr bool BIOPULSO_CONFIGURED = false;
constexpr char WIFI_SSID[] = "";
constexpr char WIFI_PASSWORD[] = "";
constexpr char API_BASE_URL[] = "https://biopulso.example.invalid";
constexpr char NODE_ID[] = "trampa-01";
constexpr char NODE_TOKEN[] = "";

// Full PEM of the trusted server CA, not a private key. No setInsecure().
constexpr char SERVER_ROOT_CA[] = R"PEM()PEM";

// Only for a controlled local bench. HTTP exposes the node token to the LAN.
constexpr bool ALLOW_INSECURE_BENCH_HTTP = false;
constexpr int CAPTURE_HOUR_UTC = 11;
constexpr bool CAPTURE_ON_FIRST_BOOT = true;
constexpr unsigned int RETRY_SECONDS = 15 * 60;
