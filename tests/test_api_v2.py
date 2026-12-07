"""The dashboard API: /api/state, ESI admission, discharge, resources, comparison."""
import pytest
from fastapi.testclient import TestClient

from src.api import app
from src.simulator import Simulator

client = TestClient(app)


@pytest.fixture(autouse=True)
def fresh_ward():
    client.post("/api/reset", json={"doctors": 1, "beds": 1})


def admit(esi, name=None, est=None):
    r = client.post("/api/patients", json={"esi": esi, "name": name, "est_mins": est})
    assert r.status_code == 201, r.text
    return r.json()


def test_state_has_everything_the_dashboard_needs():
    s = client.get("/api/state").json()
    assert {"time", "metrics", "queue", "patients", "doctors", "beds", "events", "wait_by_esi", "timeline"} <= s.keys()
    assert s["metrics"]["doctors_total"] == 1 and s["metrics"]["beds_total"] == 1


def test_esi_1_is_the_most_critical():
    p = admit(1, "Asha")
    assert p["esi"] == 1 and p["severity"] == 5


def test_first_patient_is_seen_straight_away_and_critical_jumps_the_queue():
    admit(4, "minor")  # takes the only doctor immediately
    admit(5, "least")
    admit(1, "critical")
    s = client.get("/api/state").json()
    assert [q["name"] for q in s["queue"]] == ["critical", "least"]
    assert s["queue"][0]["rank"] == 1
    assert s["metrics"]["critical_waiting"] == 1
    assert s["doctors"][0]["patient"]["name"] == "minor"


def test_discharge_frees_the_doctor_for_the_next_patient():
    first = admit(3, "first")
    admit(1, "critical")
    r = client.post(f"/api/patients/{first['id']}/discharge")
    assert r.status_code == 200 and r.json()["status"] == "DISCHARGED"
    s = client.get("/api/state").json()
    assert s["doctors"][0]["patient"]["name"] == "critical"
    assert client.post(f"/api/patients/{first['id']}/discharge").status_code == 409
    assert client.post("/api/patients/999/discharge").status_code == 404


def test_wait_time_ends_when_a_doctor_is_assigned_not_at_discharge():
    admit(3, "a", est=30)
    admit(3, "b", est=30)
    client.post("/api/tick", json={"minutes": 30})  # a discharged at 30, b assigned at 30
    client.post("/api/tick", json={"minutes": 30})  # b discharged at 60
    s = client.get("/api/state").json()
    waits = sorted(p["waited"] for p in s["patients"])
    assert waits == [0, 30]  # treatment time is not counted as waiting
    assert s["metrics"]["avg_wait"] == 15.0 and s["metrics"]["max_wait"] == 30


def test_adding_a_bed_and_doctor_starts_treatment():
    admit(3, "a")
    admit(3, "b")
    assert client.get("/api/state").json()["metrics"]["waiting"] == 1
    assert client.post("/api/beds").status_code == 201
    assert client.get("/api/state").json()["metrics"]["waiting"] == 1  # still needs a doctor
    assert client.post("/api/doctors", json={"name": "Dr Rao"}).status_code == 201
    s = client.get("/api/state").json()
    assert s["metrics"]["waiting"] == 0 and s["metrics"]["in_treatment"] == 2


def test_cannot_remove_a_busy_doctor_or_occupied_bed():
    admit(3, "a")
    s = client.get("/api/state").json()
    assert client.delete(f"/api/doctors/{s['doctors'][0]['id']}").status_code == 409
    assert client.delete(f"/api/beds/{s['beds'][0]['id']}").status_code == 409
    new = client.post("/api/doctors", json={}).json()
    assert client.delete(f"/api/doctors/{new['id']}").status_code == 204
    assert client.delete("/api/beds/999").status_code == 404


def test_timeline_follows_the_event_log():
    admit(3, "a", est=10)
    admit(3, "b", est=10)
    client.post("/api/tick", json={"minutes": 10})
    tl = client.get("/api/state").json()["timeline"]
    assert tl[-1] == {"t": 10, "waiting": 0, "in_treatment": 1}


def test_reset_with_settings_and_validation():
    r = client.post("/api/reset", json={"doctors": 3, "beds": 5, "policy": "fifo", "seed_patients": 4})
    assert r.status_code == 200
    s = client.get("/api/state").json()
    assert s["policy"] == "fifo" and s["metrics"]["doctors_total"] == 3 and s["metrics"]["arrivals"] == 4
    assert client.post("/api/patients", json={"esi": 7}).status_code == 422
    assert client.post("/api/tick", json={"minutes": -1}).status_code == 422


def test_fifo_policy_serves_in_arrival_order():
    sim = Simulator(num_doctors=1, num_beds=1, policy="fifo")
    sim.add_patient("first", severity=1, treatment_minutes=10)
    sim.add_patient("critical", severity=5)
    sim.add_patient("third", severity=1)
    sim.tick(minutes=0)
    assert sim.store.patients[sim.store.doctors[1].current_patient_id].name == "first"
    sim.tick(minutes=10)
    assert sim.store.patients[sim.store.doctors[1].current_patient_id].name == "critical"  # arrived 2nd


def test_compare_priority_beats_fifo_for_critical_patients():
    r = client.post("/api/compare", json={"duration_minutes": 480, "arrivals_per_hour": 14, "doctors": 2, "beds": 3, "seed": 7})
    assert r.status_code == 200
    body = r.json()
    pri, fifo = body["priority"]["by_esi"], body["fifo"]["by_esi"]
    assert body["patients"] > 50
    assert pri["1"]["avg_wait"] is not None and fifo["1"]["avg_wait"] is not None
    assert pri["1"]["avg_wait"] < fifo["1"]["avg_wait"]
    assert pri["2"]["avg_wait"] < fifo["2"]["avg_wait"]
    # same seed, same patients: the comparison is reproducible
    assert client.post("/api/compare", json={"seed": 7, "doctors": 2, "beds": 3, "arrivals_per_hour": 14}).json()["priority"] == body["priority"]
