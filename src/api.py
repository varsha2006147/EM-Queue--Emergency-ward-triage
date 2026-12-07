# src/api.py
"""
EM-Queue REST API.

One shared Simulator holds the ward. Every mutating request takes a lock (FastAPI runs
sync endpoints on a thread pool, so two requests could otherwise change the ward at the
same time), then snapshots to MySQL if persistence is on.

ESI vs severity: clinicians use the Emergency Severity Index, where ESI 1 is the most
critical. The simulator stores `severity` the other way round (5 = most severe), so
ESI = 6 - severity. New endpoints speak ESI; the original endpoints are kept as they
were for the vanilla-JS dashboard in web/.
"""
from __future__ import annotations

import logging
import random
import threading
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from src.db import MySQLRepository
    from src.simulator import ResourceBusy, Simulator
except ImportError:  # running from inside src/
    from db import MySQLRepository
    from simulator import ResourceBusy, Simulator

log = logging.getLogger("emqueue.api")

DEFAULT_DOCTORS, DEFAULT_BEDS = 4, 6

app = FastAPI(title="EM-Queue API", version="2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

LOCK = threading.RLock()
REPO = MySQLRepository.from_env()  # None unless MYSQL_HOST is set

GLOBAL_SIM = Simulator(num_doctors=DEFAULT_DOCTORS, num_beds=DEFAULT_BEDS)
if REPO is not None:
    REPO.init_schema()  # fail loudly at startup if MySQL is misconfigured
    restored = REPO.load(GLOBAL_SIM)
else:
    restored = False
if not restored:
    GLOBAL_SIM.seed_patients(5)


def persist() -> None:
    """Snapshot the simulator to MySQL. In-memory state stays the source of truth."""
    if REPO is None:
        return
    try:
        REPO.save(GLOBAL_SIM)
    except Exception:
        log.exception("Failed to persist simulator state to MySQL")


persist()


# ---------- shapes ----------

def esi_to_severity(esi: int) -> int:
    return 6 - esi


def patient_dict(p) -> dict:
    waited_until = p.assigned_at if p.assigned_at is not None else GLOBAL_SIM.current_time
    return {
        "id": p.id,
        "name": p.name,
        "severity": p.severity,
        "esi": p.esi,
        "status": p.status,
        "arrived_at": p.arrived_at,
        "assigned_at": p.assigned_at,
        "discharged_at": p.discharged_at,
        "waited": max(0, waited_until - p.arrived_at),
        "treatment_remaining": p.treatment_remaining,
    }


def _who(pid: Optional[int]) -> Optional[dict]:
    if pid is None:
        return None
    p = GLOBAL_SIM.store.patients[pid]
    return {"id": p.id, "name": p.name, "esi": p.esi, "remaining": max(0, p.treatment_remaining)}


def timeline(max_points: int = 120) -> list[dict]:
    """Waiting-room size and patients in treatment over time, rebuilt from the event log."""
    waiting = treating = 0
    points: dict[int, dict] = {}
    for e in GLOBAL_SIM.store.events:
        if e.event_type == "ARRIVAL":
            waiting += 1
        elif e.event_type == "ASSIGNED":
            waiting -= 1
            treating += 1
        elif e.event_type == "DISCHARGED":
            treating -= 1
        points[e.timestamp] = {"t": e.timestamp, "waiting": waiting, "in_treatment": treating}
    out = list(points.values())
    if not out or out[-1]["t"] != GLOBAL_SIM.current_time:
        out.append({"t": GLOBAL_SIM.current_time, "waiting": waiting, "in_treatment": treating})
    return out[-max_points:]


def state() -> dict:
    sim, store = GLOBAL_SIM, GLOBAL_SIM.store
    queue = sim.get_queue_snapshot()
    waits = sim._waits()
    patients = list(store.patients.values())
    est = {p.id: p.treatment_remaining for p in patients}
    return {
        "time": sim.current_time,
        "policy": sim.queue.policy,
        "storage": "mysql" if REPO is not None else "memory",
        "metrics": {
            "waiting": len(queue),
            "critical_waiting": sum(1 for q in queue if q["esi"] == 1),
            "in_treatment": sum(1 for p in patients if p.status == "IN_TREATMENT"),
            "served": sim.served_count,
            "arrivals": len(patients),
            "avg_wait": round(sum(waits) / len(waits), 1) if waits else 0.0,
            "max_wait": max(waits, default=0),
            "longest_waiting_now": max((q["waited"] for q in queue), default=0),
            "doctors_busy": sum(1 for d in store.doctors.values() if d.busy),
            "doctors_total": len(store.doctors),
            "beds_occupied": sum(1 for b in store.beds.values() if b.occupied),
            "beds_total": len(store.beds),
        },
        "queue": [{**q, "rank": i + 1, "est_mins": est[q["id"]]} for i, q in enumerate(queue)],
        "patients": [patient_dict(p) for p in sorted(patients, key=lambda p: -p.id)],
        "doctors": [{"id": d.id, "name": d.name, "busy": d.busy, "patient": _who(d.current_patient_id)}
                    for d in store.doctors.values()],
        "beds": [{"id": b.id, "occupied": b.occupied, "patient": _who(b.current_patient_id)}
                 for b in store.beds.values()],
        "events": [
            {"t": e.timestamp, "type": e.event_type, "patient_id": e.patient_id,
             "patient_name": store.patients[e.patient_id].name if e.patient_id in store.patients else None,
             "esi": store.patients[e.patient_id].esi if e.patient_id in store.patients else None,
             "details": e.details}
            for e in reversed(store.events[-40:])
        ],
        "wait_by_esi": sim.wait_stats_by_esi(),
        "timeline": timeline(),
        "weights": sim.queue.severity_weights,
        "aging_per_minute": sim.queue.aging_coef,
    }


# ---------- request bodies ----------

class AdmitIn(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)
    esi: int = Field(default=3, ge=1, le=5, description="1 = resuscitation ... 5 = non-urgent")
    est_mins: Optional[int] = Field(default=None, ge=1, le=600, description="Expected treatment minutes")


class TickIn(BaseModel):
    minutes: int = Field(default=1, ge=0, le=240)


class DoctorIn(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)


class ResetIn(BaseModel):
    doctors: int = Field(default=DEFAULT_DOCTORS, ge=1, le=30)
    beds: int = Field(default=DEFAULT_BEDS, ge=1, le=60)
    policy: Literal["priority", "fifo"] = "priority"
    seed_patients: int = Field(default=0, ge=0, le=50)


class CompareIn(BaseModel):
    duration_minutes: int = Field(default=480, ge=30, le=24 * 60)
    arrivals_per_hour: float = Field(default=8, gt=0, le=120)
    doctors: int = Field(default=3, ge=1, le=30)
    beds: int = Field(default=4, ge=1, le=60)
    seed: int = 42


# ---------- the dashboard API ----------

@app.get("/api/health")
def health():
    return {"status": "ok", "storage": "mysql" if REPO is not None else "memory"}


@app.get("/api/state")
def get_state():
    """Everything the dashboard shows, in one consistent snapshot."""
    with LOCK:
        return state()


@app.post("/api/patients", status_code=201)
def admit(body: AdmitIn):
    with LOCK:
        name = (body.name or "").strip() or f"Patient_{GLOBAL_SIM.store._next_patient_id}"
        p = GLOBAL_SIM.add_patient(name=name, severity=esi_to_severity(body.esi), treatment_minutes=body.est_mins)
        GLOBAL_SIM.assign_now()  # a free doctor and bed take them straight away
        persist()
        return patient_dict(p)


@app.post("/api/patients/{patient_id}/discharge")
def discharge(patient_id: int):
    with LOCK:
        try:
            p = GLOBAL_SIM.discharge(patient_id)
        except KeyError:
            raise HTTPException(404, "Patient not found")
        except ValueError as e:
            raise HTTPException(409, str(e))
        persist()
        return patient_dict(p)


@app.post("/api/doctors", status_code=201)
def add_doctor(body: DoctorIn):
    with LOCK:
        d = GLOBAL_SIM.add_doctor((body.name or "").strip() or None)
        persist()
        return {"id": d.id, "name": d.name, "busy": d.busy}


@app.delete("/api/doctors/{doctor_id}", status_code=204)
def remove_doctor(doctor_id: int):
    with LOCK:
        try:
            GLOBAL_SIM.remove_doctor(doctor_id)
        except KeyError:
            raise HTTPException(404, "Doctor not found")
        except ResourceBusy as e:
            raise HTTPException(409, str(e))
        persist()


@app.post("/api/beds", status_code=201)
def add_bed():
    with LOCK:
        b = GLOBAL_SIM.add_bed()
        persist()
        return {"id": b.id, "occupied": b.occupied}


@app.delete("/api/beds/{bed_id}", status_code=204)
def remove_bed(bed_id: int):
    with LOCK:
        try:
            GLOBAL_SIM.remove_bed(bed_id)
        except KeyError:
            raise HTTPException(404, "Bed not found")
        except ResourceBusy as e:
            raise HTTPException(409, str(e))
        persist()


@app.post("/api/reset")
def reset_sim(body: Optional[ResetIn] = None):
    """Start a fresh ward. With no body: 4 doctors, 6 beds, priority triage, empty queue."""
    global GLOBAL_SIM
    body = body or ResetIn()
    with LOCK:
        GLOBAL_SIM = Simulator(num_doctors=body.doctors, num_beds=body.beds, policy=body.policy)
        if body.seed_patients:
            GLOBAL_SIM.seed_patients(body.seed_patients)
            GLOBAL_SIM.assign_now()
        if REPO is not None:
            try:
                REPO.reset()
            except Exception:
                log.exception("Failed to clear MySQL data on reset")
            persist()
        return {"status": "reset", "message": "Simulation reset successfully"}


def _arrivals(duration: int, per_hour: float, seed: int) -> list[tuple[int, int, int]]:
    """Seeded arrivals: (minute, severity, treatment_minutes). Same seed -> same patients."""
    rng = random.Random(seed)
    out, t = [], 0.0
    while True:
        t += rng.expovariate(per_hour / 60)  # Poisson process: exponential gaps
        if t >= duration:
            return out
        esi = rng.choices([1, 2, 3, 4, 5], weights=[3, 12, 35, 35, 15])[0]
        sev = esi_to_severity(esi)
        treatment = max(5, int(rng.gauss(35 - sev * 4, 6)))
        out.append((int(t), sev, treatment))


def _run(policy: str, arrivals, body: CompareIn) -> dict:
    sim = Simulator(num_doctors=body.doctors, num_beds=body.beds, policy=policy)
    i = 0
    for minute in range(body.duration_minutes):
        while i < len(arrivals) and arrivals[i][0] == minute:
            _, sev, treat = arrivals[i]
            sim.add_patient(name=f"P{i + 1}", severity=sev, treatment_minutes=treat)
            i += 1
        sim.tick(minutes=1)
    # Arrivals stop; keep the ward running until everyone has been seen, so both
    # policies are judged on exactly the same patients.
    drain = 0
    while not sim.queue.is_empty() and drain < 24 * 60:
        sim.tick(minutes=1)
        drain += 1
    waits = sim._waits()
    return {
        "policy": policy,
        "seen": len(waits),
        "avg_wait": round(sum(waits) / len(waits), 1) if waits else 0.0,
        "max_wait": max(waits, default=0),
        "by_esi": sim.wait_stats_by_esi(),
    }


@app.post("/api/compare")
def compare(body: CompareIn):
    """Run the SAME stream of patients through priority triage and through first-come-first-served."""
    arrivals = _arrivals(body.duration_minutes, body.arrivals_per_hour, body.seed)
    return {
        "patients": len(arrivals),
        "settings": body.model_dump(),
        "priority": _run("priority", arrivals, body),
        "fifo": _run("fifo", arrivals, body),
    }


# ---------- original endpoints (used by the vanilla dashboard in web/) ----------

class PatientIn(BaseModel):
    name: Optional[str] = None
    triage_ui: int = Field(default=3, ge=1, le=5)
    severity: Optional[int] = Field(default=None, ge=1, le=5)
    est_mins: Optional[int] = Field(default=None, ge=1, le=600)


@app.post("/api/patient")
def add_patient_legacy(payload: PatientIn):
    """triage_ui 1 = most critical (ESI), or pass `severity` 1-5 (5 = most severe)."""
    with LOCK:
        severity = payload.severity or esi_to_severity(payload.triage_ui)
        name = payload.name or f"Patient_{random.randint(1000, 9999)}"
        p = GLOBAL_SIM.add_patient(name=name, severity=severity, treatment_minutes=payload.est_mins)
        persist()
        return {"status": "ok", "patient": patient_dict(p)}


@app.post("/api/seed")
def seed(n: int = 5):
    if not 1 <= n <= 100:
        raise HTTPException(422, "n must be 1-100")
    with LOCK:
        GLOBAL_SIM.seed_patients(n)
        GLOBAL_SIM.assign_now()
        persist()
        return {"seeded": n}


@app.get("/api/queue")
def get_queue():
    with LOCK:
        return GLOBAL_SIM.get_queue_snapshot()


@app.get("/api/resources")
def get_resources():
    with LOCK:
        r = GLOBAL_SIM.get_resources_snapshot()
        r["patients"] = [patient_dict(p) for p in GLOBAL_SIM.store.patients.values()]
        return r


@app.post("/api/assign_next")
def assign_next():
    with LOCK:
        GLOBAL_SIM.assign_now()
        persist()
        return {"assigned": True}


@app.post("/api/tick")
def tick(payload: TickIn):
    with LOCK:
        GLOBAL_SIM.tick(minutes=payload.minutes)
        persist()
        return {"ok": True, "time": GLOBAL_SIM.current_time}


@app.get("/api/events")
def events():
    with LOCK:
        return [
            {"timestamp": e.timestamp, "event_type": e.event_type, "patient_id": e.patient_id, "details": e.details}
            for e in GLOBAL_SIM.store.events
        ]


@app.get("/api/patients")
def patients():
    with LOCK:
        return [patient_dict(p) for p in GLOBAL_SIM.store.patients.values()]


class SimPayload(BaseModel):
    duration_minutes: int = Field(default=60, ge=1, le=24 * 60)
    poisson_lambda_per_min: float = Field(default=0.5, gt=0, le=5)
    resources: dict = {}
    seed: Optional[int] = None


@app.post("/api/simulate")
def simulate(payload: SimPayload):
    """Run a separate Poisson-arrival simulation (doesn't touch the live ward)."""
    body = CompareIn(
        duration_minutes=max(30, payload.duration_minutes),
        arrivals_per_hour=min(120, payload.poisson_lambda_per_min * 60),
        doctors=int(payload.resources.get("doctors", 4)),
        beds=int(payload.resources.get("beds", 6)),
        seed=payload.seed if payload.seed is not None else random.randint(0, 10**6),
    )
    return _run("priority", _arrivals(body.duration_minutes, body.arrivals_per_hour, body.seed), body)
