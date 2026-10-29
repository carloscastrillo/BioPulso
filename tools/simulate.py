"""Send clearly labelled synthetic readings through the actual HTTP API."""
import argparse
import json
import math
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description="Demo multinodo con datos simulados")
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--token-file", type=Path, default=ROOT / "data" / "admin-token.txt")
    parser.add_argument("--samples", type=int, default=24)
    args = parser.parse_args()
    if not 1 <= args.samples <= 1000:
        parser.error("samples debe estar entre 1 y 1000")
    admin = args.token_file.read_text(encoding="utf-8").strip()
    auth = {"Authorization": f"Bearer {admin}"}
    boot = uuid.uuid4().hex
    with httpx.Client(base_url=args.url, timeout=20) as client:
        for index, (node_id, label, profile) in enumerate([
            ("demo-albahaca", "Albahaca · terraza [SIMULADO]", "basil"),
            ("demo-tomate", "Tomate · huerto [SIMULADO]", "tomato"),
            ("demo-romero", "Romero · entrada [SIMULADO]", "rosemary"),
        ]):
            response = client.post("/api/v1/nodes", headers=auth, json={"node_id": node_id, "label": label, "profile_id": profile})
            if response.status_code not in (201, 409):
                response.raise_for_status()
            response = client.patch(f"/api/v1/nodes/{node_id}", headers=auth, json={"moisture_low": 25.0, "moisture_high": 80.0})
            response.raise_for_status()
            for sequence in range(args.samples):
                moisture = round(60 - 15 * index + 10 * math.sin(sequence / 5) - sequence * .15, 1)
                payload = {"schema_version": 1, "node_id": node_id, "boot_id": boot,
                           "sequence": sequence, "uptime_ms": sequence * 300000,
                           "soil_raw": round(3000 - moisture * 15), "soil_moisture_pct": moisture,
                           "soil_temp_c": 21.5 + index, "air_temp_c": 24.3, "air_humidity_pct": 62.0,
                           "illuminance_lux": 1450.0 + 4500 * index, "rssi_dbm": -58 - index * 6,
                           "calibration_id": "SIMULATED-not-a-real-calibration"}
                payload["observed_at"] = (datetime.now(timezone.utc) - timedelta(minutes=5 * (args.samples - 1 - sequence))).isoformat()
                r = client.post("/api/v1/readings", headers=auth, json=payload)
                r.raise_for_status()
        node_id = "demo-trampa"
        r = client.post("/api/v1/nodes", headers=auth, json={"node_id": node_id, "label": "Trampa · huerto [SIMULADO]", "kind": "camera", "parent_node_id": "demo-tomate"})
        if r.status_code not in (201, 409):
            r.raise_for_status()
        image = np.full((360, 420, 3), 170, np.uint8)
        image[70:290, 90:310] = (0, 220, 220)
        for x, y in [(40, 35), (345, 35), (40, 310), (345, 310)]:
            image[y:y + 20, x:x + 20] = 20
            image[y + 5:y + 15, x + 5:x + 15] = 225
        for stage in ("clean", "marked"):
            if stage == "marked":
                image[80:280, 100:120] = 15
            ok, encoded = cv2.imencode(".jpg", image)
            assert ok
            r = client.post(f"/api/v1/nodes/{node_id}/trap/image", headers={**auth, "Content-Type": "image/jpeg"}, content=encoded.tobytes())
            r.raise_for_status()
            if stage == "clean":
                r = client.post(f"/api/v1/nodes/{node_id}/trap/calibrate", headers=auth, json={"roi": [100, 80, 200, 200]})
                r.raise_for_status()
        print(json.dumps({"simulation": True, "nodes": 4, "readings_sent": args.samples * 3, "trap_coverage_pct": r.json()["coverage_pct"], "url": args.url}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
