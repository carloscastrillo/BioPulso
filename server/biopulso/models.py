from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

NodeId = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]{0,47}$")]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class NodeCreate(StrictModel):
    node_id: NodeId
    label: str = Field(min_length=1, max_length=80)
    kind: Literal["sensor", "camera"] = "sensor"
    profile_id: str = Field(default="generic", max_length=48)
    parent_node_id: NodeId | None = None


class NodeUpdate(StrictModel):
    label: str | None = Field(default=None, min_length=1, max_length=80)
    profile_id: str | None = Field(default=None, max_length=48)
    moisture_low: float | None = Field(default=None, ge=0, le=100)
    moisture_high: float | None = Field(default=None, ge=0, le=100)
    stale_after_minutes: int | None = Field(default=None, ge=10, le=10080)
    trap_review_pct: float | None = Field(default=None, ge=1, le=60)


class Reading(StrictModel):
    schema_version: Literal[1]
    node_id: NodeId
    boot_id: str = Field(pattern=r"^[a-zA-Z0-9-]{8,64}$")
    sequence: int = Field(ge=0, le=4294967295)
    uptime_ms: int = Field(ge=0, le=9007199254740991)
    soil_raw: int | None = Field(default=None, ge=0, le=4095)
    soil_moisture_pct: float | None = Field(default=None, ge=0, le=100)
    soil_temp_c: float | None = Field(default=None, ge=-55, le=125)
    air_temp_c: float | None = Field(default=None, ge=-40, le=125)
    air_humidity_pct: float | None = Field(default=None, ge=0, le=100)
    illuminance_lux: float | None = Field(default=None, ge=0, le=200000)
    rssi_dbm: int | None = Field(default=None, ge=-127, le=0)
    calibration_id: str | None = Field(default=None, min_length=1, max_length=64)
    observed_at: str | None = Field(default=None, max_length=40)

    @field_validator("schema_version", mode="before")
    @classmethod
    def exact_version(cls, value):
        if type(value) is not int or value != 1:
            raise ValueError("schema_version debe ser el entero 1")
        return value

    @model_validator(mode="after")
    def calibrated_percentage(self):
        if self.soil_moisture_pct is not None and (not self.calibration_id or self.soil_raw is None):
            raise ValueError("La humedad relativa requiere soil_raw y calibration_id")
        if self.observed_at is not None:
            date = datetime.fromisoformat(self.observed_at.replace("Z", "+00:00"))
            if date.tzinfo is None:
                raise ValueError("observed_at debe incluir zona horaria")
            if (date - datetime.now(timezone.utc)).total_seconds() > 300:
                raise ValueError("observed_at está en el futuro")
            self.observed_at = date.astimezone(timezone.utc).isoformat()
        return self


class LabSample(StrictModel):
    measured_at: str = Field(max_length=40)
    method: str = Field(min_length=5, max_length=240)
    ph: float | None = Field(default=None, ge=0, le=14)
    ec_us_cm: float | None = Field(default=None, ge=0, le=200000)
    temperature_c: float | None = Field(default=None, ge=0, le=60)
    notes: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def validate_sample(self):
        if self.ph is None and self.ec_us_cm is None:
            raise ValueError("Indica pH o EC, con el método de medida")
        date = datetime.fromisoformat(self.measured_at.replace("Z", "+00:00"))
        if date.tzinfo is None:
            raise ValueError("La fecha debe incluir zona horaria")
        if date > datetime.now(timezone.utc):
            raise ValueError("La medición no puede estar en el futuro")
        self.measured_at = date.astimezone(timezone.utc).isoformat()
        return self


class TrapCalibration(StrictModel):
    roi: list[int] = Field(min_length=4, max_length=4)
