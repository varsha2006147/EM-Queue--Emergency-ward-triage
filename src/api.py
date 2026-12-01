# src/api.py
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import asyncio, random, json, logging

try:
    from src.simulator import Simulator
    from src.db import MySQLRepository
except ImportError:
    from simulator import Simulator
    from db import MySQLRepository

log = logging.getLogger("emqueue.api")

app = FastAPI(title="EM-Queue Minimal API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Optional MySQL persistence (enabled when MYSQL_HOST is set; otherwise in-memory only)
REPO = MySQLRepository.from_env()

def persist():
    """Snapshot the simulator to MySQL. In-memory state stays the source of truth."""
    if REPO is None:
        return
    try:
        REPO.save(GLOBAL_SIM)
    except Exception:
        log.exception("Failed to persist simulator state to MySQL")

# Global simulator for interactive use
GLOBAL_SIM = Simulator(num_doctors=4, num_beds=6)
if REPO is not None:
    REPO.init_schema()          # fail loudly at startup if MySQL is misconfigured
    restored = REPO.load(GLOBAL_SIM)
else:
    restored = False
if not restored:
    try:
        GLOBAL_SIM.seed_patients(5)
    except Exception:
        pass
    persist()

# Models
class PatientIn(BaseModel):
    name: str = None
    triage_ui: int = 3
    severity: int = None
    est_mins: int = None

class TickIn(BaseModel):
    minutes: int = 1

# Helpers to adapt to your store/patient shape
def patient_to_dict(p):
    # supports dataclass or dict-like
    if p is None: return {}
    if isinstance(p, dict):
        return p
    out = {}
    for attr in ['id','patient_id','name','severity','triage','arrived_at','arrival','status','treatment_remaining','est_mins']:
        if hasattr(p, attr):
            out[attr] = getattr(p, attr)
    # ensure id field
    if 'id' not in out and 'patient_id' in out:
        out['id'] = out['patient_id']
    return out

def get_store_events():
    st = getattr(GLOBAL_SIM, 'store', None)
    if not st: return []
    evs = getattr(st, 'events', None)
    if evs is None: return []
    # convert event objects to dicts
    out = []
    for e in evs:
        if isinstance(e, dict):
            out.append(e)
        else:
            d = {}
            for k in ['timestamp','event_type','patient_id','details','type','t','pid']:
                if hasattr(e, k):
                    d[k] = getattr(e, k)
            out.append(d)
    return out

@app.get("/api/health")
def health():
    return {"status": "ok", "storage": "mysql" if REPO is not None else "memory"}

@app.post("/api/patient")
def add_patient(payload: PatientIn):
    tri_ui = payload.triage_ui
    # map UI triage 1..5 (1 critical) to backend severity; if payload provides severity use it
    if payload.severity:
        severity = int(payload.severity)
    else:
        map_ui = {1:5,2:4,3:3,4:2,5:1}
        severity = map_ui.get(int(tri_ui), 3)
    name = payload.name or f"Patient_{random.randint(1000,9999)}"
    try:
        # call add_patient on GLOBAL_SIM
        p = GLOBAL_SIM.add_patient(name=name, severity=severity)
        # try to set est_mins if store supports it
        if payload.est_mins is not None:
            try:
                st = GLOBAL_SIM.store
                pid = getattr(p, 'id', getattr(p, 'patient_id', None))
                if pid and hasattr(st, 'patients') and pid in st.patients:
                    rec = st.patients[pid]
                    try:
                        setattr(rec, 'treatment_remaining', int(payload.est_mins))
                    except Exception:
                        # if dict-like
                        try:
                            rec['treatment_remaining'] = int(payload.est_mins)
                        except Exception:
                            pass
            except Exception:
                pass
        persist()
        return JSONResponse({"status":"ok", "patient": patient_to_dict(p)})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/seed")
def seed(n: int = 5):
    try:
        GLOBAL_SIM.seed_patients(int(n))
        persist()
        return {"seeded": int(n)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/queue")
def get_queue():
    try:
        q = GLOBAL_SIM.get_queue_snapshot()
        return q
    except Exception:
        # fallback inspect store
        st = getattr(GLOBAL_SIM, 'store', None)
        if st and hasattr(st, 'patients'):
            # return non-assigned patients
            try:
                res = []
                for pid, p in st.patients.items():
                    pd = patient_to_dict(p)
                    if pd.get('status') != 'treating':
                        res.append(pd)
                return res
            except Exception:
                return []
        return []

@app.get("/api/resources")
def get_resources():
    try:
        r = GLOBAL_SIM.get_resources_snapshot()
        # try to include patients list too
        st = getattr(GLOBAL_SIM, 'store', None)
        patients = []
        if st and hasattr(st, 'patients'):
            for pid, p in (st.patients.items() if isinstance(st.patients, dict) else []):
                patients.append(patient_to_dict(p))
        if isinstance(r, dict):
            r['patients'] = patients
        return r
    except Exception:
        return {"doctors": [], "beds": [], "metrics": {}, "patients": []}

@app.post("/api/assign_next")
def assign_next():
    try:
        if hasattr(GLOBAL_SIM, '_assign_waiting_patients'):
            GLOBAL_SIM._assign_waiting_patients()
        else:
            # if no dedicated function, try ticking 0/1 to cause assignment
            try:
                GLOBAL_SIM.tick(minutes=0)
            except Exception:
                try:
                    GLOBAL_SIM.tick()
                except Exception:
                    pass
        persist()
        return {"assigned": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tick")
def tick(payload: TickIn):
    try:
        GLOBAL_SIM.tick(minutes=payload.minutes)
        persist()
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/events")
def events():
    return get_store_events()

@app.get("/api/patients")
def patients():
    st = getattr(GLOBAL_SIM, 'store', None)
    out = []
    if st and hasattr(st, 'patients'):
        for pid, p in (st.patients.items() if isinstance(st.patients, dict) else []):
            out.append(patient_to_dict(p))
    return out

# Optional: basic /simulate wrapper - runs a fresh sim quickly (non-blocking subtle)
class SimPayload(BaseModel):
    duration_minutes: int = 60
    poisson_lambda_per_min: float = 0.5
    resources: dict = {}
    seed: int = None

@app.post("/api/simulate")
def simulate(payload: SimPayload):
    if payload.duration_minutes <= 0:
        raise HTTPException(400, "duration_minutes must be > 0")
    sim = Simulator(num_doctors=payload.resources.get("doctors",4), num_beds=payload.resources.get("beds",6))
    if payload.seed is not None:
        random.seed(int(payload.seed))
    # simple poisson arrival & run
    import random as _r
    for minute in range(payload.duration_minutes):
        lam = payload.poisson_lambda_per_min
        # sample k by Poisson approx
        L = pow(2.718281828459045, -lam)
        k = 0; p = 1.0
        while p > L:
            k += 1; p *= _r.random()
        k = max(0, k-1)
        for i in range(k):
            name = f"P_{minute}_{i}"
            # random triage severity (1..5) biased toward lower acuity
            rr = _r.random()
            if rr < 0.05: sev = 1
            elif rr < 0.18: sev = 2
            elif rr < 0.45: sev = 3
            elif rr < 0.8: sev = 4
            else: sev = 5
            sim.add_patient(name=name, severity=sev)
        # advance
        try:
            sim.tick(minutes=1)
        except TypeError:
            sim.tick()
    # gather outputs
    try:
        resources = sim.get_resources_snapshot()
    except Exception:
        resources = {}
    events = []
    try:
        st = getattr(sim, 'store', None)
        if st and hasattr(st, 'events'):
            for e in st.events:
                if isinstance(e, dict):
                    events.append(e)
                else:
                    events.append({k: getattr(e,k) for k in ['timestamp','event_type','patient_id','details'] if hasattr(e,k)})
    except Exception:
        pass
    # minimal patients list
    patients = []
    try:
        st = getattr(sim, 'store', None)
        if st and hasattr(st, 'patients'):
            for pid, p in st.patients.items():
                patients.append(patient_to_dict(p))
    except Exception:
        pass
    return {"metrics": resources.get("metrics", {}), "events": events, "patients": patients, "resources": resources}

@app.post("/api/reset")
def reset_sim():
    global GLOBAL_SIM
    # Re-initialize the simulator with default values
    GLOBAL_SIM = Simulator(num_doctors=4, num_beds=6)
    if REPO is not None:
        try:
            REPO.reset()
        except Exception:
            log.exception("Failed to clear MySQL data on reset")
        persist()
    return {"status": "reset", "message": "Simulation reset successfully"}
