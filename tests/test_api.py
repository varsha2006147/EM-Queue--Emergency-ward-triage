from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)


def test_add_patient_maps_ui_triage_to_severity():
    r = client.post("/api/patient", json={"name": "Asha", "triage_ui": 1})
    assert r.status_code == 200
    assert r.json()["patient"]["severity"] == 5  # UI level 1 = most critical


def test_queue_and_resources_endpoints():
    assert client.get("/api/queue").status_code == 200
    body = client.get("/api/resources").json()
    assert {"doctors", "beds", "metrics"} <= body.keys()


def test_reset_restores_defaults():
    client.post("/api/reset")
    assert len(client.get("/api/resources").json()["doctors"]) == 4
