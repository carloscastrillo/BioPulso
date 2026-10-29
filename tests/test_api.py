import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from biopulso.app import create_app

ADMIN = "test-admin-credential-012345678901234567890"
TEST_NOW = datetime.now(timezone.utc).isoformat()


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path, ADMIN)) as c:
        yield c


def admin():
    return {"Authorization": f"Bearer {ADMIN}"}


def node(client, name="plant-01", kind="sensor"):
    response = client.post("/api/v1/nodes", headers=admin(), json={"node_id": name, "label": "Planta de prueba", "kind": kind})
    assert response.status_code == 201, response.text
    return {"Authorization": f"Bearer {response.json()['token']}"}


def reading(**kwargs):
    return {"schema_version": 1, "node_id": "plant-01", "boot_id": "boot-test-01", "sequence": 0,
            "uptime_ms": 1000, "soil_raw": 2000, "soil_moisture_pct": 45.0,
            "calibration_id": "substrate-01", "soil_temp_c": 22.4,
            "observed_at": TEST_NOW, **kwargs}


def test_end_to_end_isolation_idempotency_history(client):
    auth = node(client)
    other = node(client, "plant-02")
    assert client.post("/api/v1/readings", headers=other, json=reading()).status_code == 403
    assert client.get("/api/v1/nodes", headers=auth).status_code == 403
    assert client.post("/api/v1/readings", headers=auth, json=reading()).status_code == 201
    assert client.post("/api/v1/readings", headers=auth, json=reading()).json()["duplicate"] is True
    assert client.post("/api/v1/readings", headers=auth, json=reading(soil_raw=2100)).status_code == 409
    data = client.get("/api/v1/nodes/plant-01/readings", headers=admin()).json()
    assert len(data) == 1 and data[0]["soil_temp_c"] == 22.4
    rows = client.get("/api/v1/nodes", headers=admin()).json()
    assert "token_hash" not in rows[0] and "token" not in rows[0]
    assert rows[1]["latest"] is None


@pytest.mark.parametrize("changes", [
    {"soil_moisture_pct": -1.0}, {"soil_moisture_pct": 101.0}, {"calibration_id": None},
    {"soil_raw": None}, {"soil_raw": True}, {"sequence": True}, {"soil_temp_c": "23"},
    {"soil_temp_c": -127.0}, {"schema_version": 2}, {"node_id": "../bad"},
    {"npk": 30}, {"rssi_dbm": 25}, {"soil_raw": 4096},
    {"schema_version": True}, {"observed_at": "2999-01-01T00:00:00Z"},
])
def test_rejects_invalid_readings(client, changes):
    auth = node(client)
    assert client.post("/api/v1/readings", headers=auth, json=reading(**changes)).status_code == 422


def test_uncalibrated_and_missing_sensors_are_not_zero(client):
    auth = node(client)
    data = reading(soil_moisture_pct=None, calibration_id=None, soil_temp_c=None)
    assert client.post("/api/v1/readings", headers=auth, json=data).status_code == 201
    row = client.get("/api/v1/nodes", headers=admin()).json()[0]
    assert row["latest"]["soil_moisture_pct"] is None
    assert row["observation"]["status"] == "review"


def test_duplicate_json_nonfinite_extra_large_body(client):
    auth = node(client)
    headers = {**auth, "Content-Type": "application/json"}
    for body in ['{"node_id":"a","node_id":"b"}', '{"soil_temp_c":NaN}', '{"soil_temp_c":Infinity}']:
        assert client.post("/api/v1/readings", headers=headers, content=body).status_code == 422
    assert client.post("/api/v1/readings", headers=headers, content=" " * 20000).status_code == 413
    assert client.post("/api/v1/readings", headers=auth, content="{}").status_code == 415


def test_profiles_and_local_thresholds(client):
    auth = node(client)
    assert client.patch("/api/v1/nodes/plant-01", headers=admin(), json={"profile_id": "imaginary"}).status_code == 422
    assert client.patch("/api/v1/nodes/plant-01", headers=admin(), json={"moisture_low": 70.0, "moisture_high": 20.0}).status_code == 422
    assert client.patch("/api/v1/nodes/plant-01", headers=admin(), json={"label": None}).status_code == 422
    assert client.patch("/api/v1/nodes/plant-01", headers=admin(), json={"moisture_low": 50.0, "moisture_high": 80.0}).status_code == 200
    client.post("/api/v1/readings", headers=auth, json=reading())
    row = client.get("/api/v1/nodes", headers=admin()).json()[0]
    assert any("debajo" in m for m in row["observation"]["messages"])
    assert client.patch("/api/v1/nodes/plant-01", headers=admin(), json={"moisture_low": None, "moisture_high": None}).status_code == 200


def test_offline_does_not_claim_healthy(client):
    auth = node(client)
    client.post("/api/v1/readings", headers=auth, json=reading())
    with client.app.state.store.connect() as db:
        db.execute("UPDATE readings SET received_at=?", ((datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(),))
    row = client.get("/api/v1/nodes", headers=admin()).json()[0]
    assert row["observation"]["status"] == "stale"


def test_credentials_rotation_and_admin_required(client):
    old = node(client)
    assert client.get("/api/v1/nodes").status_code == 401
    assert client.get("/api/v1/nodes", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert client.post("/api/v1/nodes/plant-01/rotate-token", headers=old).status_code == 403
    new = client.post("/api/v1/nodes/plant-01/rotate-token", headers=admin()).json()["token"]
    assert client.post("/api/v1/readings", headers=old, json=reading()).status_code == 401
    assert client.post("/api/v1/readings", headers={"Authorization": f"Bearer {new}"}, json=reading()).status_code == 201


def test_lab_requires_method_units_and_real_date(client):
    node(client)
    payload = {"measured_at": "2026-01-01T12:00:00+01:00", "method": "Extracto 1:2 agua destilada", "ph": 6.7, "ec_us_cm": 840.0}
    assert client.post("/api/v1/nodes/plant-01/lab", headers=admin(), json=payload).status_code == 201
    for changes in ({"ph": 15}, {"ph": None, "ec_us_cm": None}, {"measured_at": "2026-01-01T12:00:00"}, {"method": "x"}, {"measured_at": "2999-01-01T00:00:00Z"}):
        assert client.post("/api/v1/nodes/plant-01/lab", headers=admin(), json={**payload, **changes}).status_code == 422
    assert client.get("/api/v1/nodes", headers=admin()).json()[0]["lab"]["ec_us_cm"] == 840.0


def test_node_constraints_and_camera_permissions(client):
    sensor = node(client)
    camera = node(client, "camera-01", "camera")
    assert client.post("/api/v1/nodes", headers=admin(), json={"node_id": "admin", "label": "x"}).status_code == 422
    assert client.post("/api/v1/nodes", headers=admin(), json={"node_id": "plant-01", "label": "x"}).status_code == 409
    assert client.post("/api/v1/nodes/plant-01/trap/image", headers={**sensor, "Content-Type": "image/jpeg"}, content=b"bad").status_code == 422
    assert client.post("/api/v1/nodes/camera-01/trap/image", headers={**sensor, "Content-Type": "image/jpeg"}, content=b"bad").status_code == 403
    assert client.post("/api/v1/nodes/camera-01/trap/image", headers={**camera, "Content-Type": "image/jpeg"}, content=b"bad").status_code == 422
    assert client.post("/api/v1/nodes/camera-01/trap/image", headers={**camera, "Content-Type": "image/jpeg"}, content=b"0" * (2 * 1024 * 1024 + 1)).status_code == 413
    assert client.post("/api/v1/nodes/camera-01/trap/calibrate", headers=admin(), json={"roi": [0, 0, 10, 10]}).status_code == 409


def test_persistence_backup(tmp_path):
    data_dir = tmp_path / "db"
    with TestClient(create_app(data_dir, ADMIN)) as client:
        auth = node(client)
        client.post("/api/v1/readings", headers=auth, json=reading())
        backup = tmp_path / "backup.sqlite3"
        client.app.state.store.backup(backup)
    with TestClient(create_app(data_dir, ADMIN)) as client:
        assert len(client.get("/api/v1/nodes/plant-01/readings", headers=admin()).json()) == 1
    import sqlite3
    with sqlite3.connect(backup) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert db.execute("SELECT COUNT(*) FROM readings").fetchone()[0] == 1


def test_static_panel_and_no_default_admin(client, tmp_path):
    assert client.get("/").status_code == 200
    assert "script-src 'self'" in client.get("/").headers["content-security-policy"]
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/healthz").json()["status"] == "ok"
    assert client.get("/docs").status_code == 404
    with pytest.raises(RuntimeError):
        create_app(tmp_path, "short")


def test_schema_export_is_serializable():
    from biopulso.models import Reading
    assert json.loads(json.dumps(Reading.model_json_schema()))["additionalProperties"] is False


def test_delayed_sample_is_stale_even_when_received_now(client):
    auth = node(client)
    observed = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
    client.post("/api/v1/readings", headers=auth, json=reading(observed_at=observed))
    assert client.get("/api/v1/nodes", headers=admin()).json()[0]["observation"]["status"] == "stale"


def test_camera_pipeline_and_user_threshold(client):
    from test_vision import ROI, card_image, encode
    camera = node(client, "camera-01", "camera")
    headers = {**camera, "Content-Type": "image/jpeg"}
    image = card_image()
    r = client.post("/api/v1/nodes/camera-01/trap/image", headers=headers, content=encode(image))
    assert r.status_code == 200 and r.json()["status"] == "uncalibrated"
    assert client.post("/api/v1/nodes/camera-01/trap/calibrate", headers=camera, json={"roi": ROI}).status_code == 403
    r = client.post("/api/v1/nodes/camera-01/trap/calibrate", headers=admin(), json={"roi": ROI})
    assert r.status_code == 200 and r.json()["result"]["coverage_pct"] < 0.5
    image[80:280, 100:160] = 15
    r = client.post("/api/v1/nodes/camera-01/trap/image", headers=headers, content=encode(image))
    assert r.json()["coverage_pct"] == pytest.approx(30, abs=1)
    row = client.get("/api/v1/nodes", headers=admin()).json()[0]
    assert row["observation"]["status"] == "review"
    assert client.patch("/api/v1/nodes/camera-01", headers=admin(), json={"trap_review_pct": 40.0}).status_code == 200
    assert client.get("/api/v1/nodes", headers=admin()).json()[0]["observation"]["status"] == "observing"
    assert client.get("/api/v1/nodes/camera-01/trap/image", headers=admin()).headers["content-type"] == "image/jpeg"


def test_four_points_on_one_hub_keep_individual_data_and_credentials(client):
    # One physical boot, four logical plants. Global hub sequence may have gaps
    # for a particular plant; each retains its own calibration and history.
    auths = [node(client, f"hub-plant-{i}") for i in range(4)]
    for cycle in range(2):
        for i, auth in enumerate(auths):
            payload = reading(node_id=f"hub-plant-{i}", boot_id="shared-hub-boot-01",
                              sequence=4 * cycle + i, soil_raw=2100 + i * 100,
                              soil_temp_c=18.0 + i, soil_moisture_pct=30.0 + i * 10,
                              calibration_id=f"substrate-{i}")
            response = client.post("/api/v1/readings", headers=auth, json=payload)
            assert response.status_code == 201
            assert client.post("/api/v1/readings", headers=auth, json=payload).json()["duplicate"]
            assert client.post("/api/v1/readings", headers=auths[(i + 1) % 4], json=payload).status_code == 403
    for i in range(4):
        history = client.get(f"/api/v1/nodes/hub-plant-{i}/readings", headers=admin()).json()
        assert len(history) == 2
        assert all(r["soil_temp_c"] == 18.0 + i and r["calibration_id"] == f"substrate-{i}" for r in history)
