from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

# import the simulator instance
from .simulator import Simulator

app = FastAPI(title="EM-Queue Backend (Phase-2)")

# single global simulator instance
sim = Simulator(num_doctors=3, num_beds=6)

class PatientCreate(BaseModel):
    name: str
    severity: int

class TickRequest(BaseModel):
    minutes: int = 1

# --- basic endpoints (keep these) ---
@app.get("/")
def root():
    return {"message": "EM-Queue backend running"}

@app.post("/api/patient")
def add_patient(body: PatientCreate):
    p = sim.add_patient(name=body.name, severity=body.severity)
    return {"patient_id": p["id"]} if isinstance(p, dict) else {"patient_id": p.id}

@app.post("/api/seed")
def seed(n: int = 10):
    sim.seed_patients(n)
    return {"seeded": n}

@app.post("/api/tick")
def tick(body: TickRequest):
    sim.tick(minutes=body.minutes)
    return {"current_time": sim.current_time}

@app.get("/api/queue")
def get_queue():
    return sim.get_queue_snapshot()

@app.get("/api/resources")
def get_resources():
    return sim.get_resources_snapshot()

@app.get("/api/events")
def get_events():
    return sim.get_events()

# --- Phase-2 helper endpoints ---
@app.get("/api/patients")
def api_get_all_patients():
    return sim.get_all_patients()

@app.get("/api/patient/{patient_id}")
def api_get_patient(patient_id: int):
    p = sim.get_patient(patient_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return p

@app.post("/api/clear")
def api_clear():
    sim.clear_all()
    return {"status": "cleared"}

@app.get("/api/events_sorted")
def api_events_sorted():
    return sim.get_event_log()

@app.post("/api/aging")
def api_set_aging(enable: bool):
    sim.set_aging(enable)
    return {"enable_aging": sim.queue.enable_aging}

@app.post("/api/reset")
def api_reset(num_doctors: int = 3, num_beds: int = 6):
    sim.reset(num_doctors=num_doctors, num_beds=num_beds)
    return {"status": "reset", "doctors": num_doctors, "beds": num_beds}

@app.get("/api/stats")
def api_stats():
    return sim.get_stats()

@app.get("/api/live")
def api_live():
    return sim.get_live_dashboard()
