#pragma once
#include "settings.h"

struct PointConfig {
  uint8_t soilPin;
  uint8_t temperaturePin;
  const char *nodeId;
  const char *token;
  int dryRaw;
  int wetRaw;
  const char *calibrationId;
};

#ifdef BIOPULSO_HUB_MODE
// Four independent ADC1 inputs and four separate 1-Wire buses. WROOM only.
// Override the initializer in secrets.h; empty credentials disable networking.
#ifndef BIOPULSO_HUB_POINTS
#define BIOPULSO_HUB_POINTS { \
  {34, 4,  "", "", -1, -1, ""}, \
  {35, 16, "", "", -1, -1, ""}, \
  {32, 17, "", "", -1, -1, ""}, \
  {33, 25, "", "", -1, -1, ""} \
}
#endif
const PointConfig kPoints[] = BIOPULSO_HUB_POINTS;
#else
const PointConfig kPoints[] = {{34, 4, BIOPULSO_NODE_ID, BIOPULSO_NODE_TOKEN,
  BIOPULSO_SOIL_DRY_RAW, BIOPULSO_SOIL_WET_RAW, BIOPULSO_CALIBRATION_ID}};
#endif

constexpr size_t kPointCount = sizeof(kPoints) / sizeof(kPoints[0]);
static_assert(kPointCount >= 1 && kPointCount <= 4, "Use one to four points");
