# EM-Queue: Emergency Ward Triage

A live emergency-ward simulator. Patients are triaged on the Emergency Severity Index (ESI), ranked in a priority queue that also rewards time waited, and sent to a doctor the moment a doctor **and** a bed are both free. A React dashboard shows the ward as it runs, and a built-in experiment compares triage against first come, first served on the same stream of patients.

![CI](https://github.com/varsha2006147/EM-Queue--Emergency-ward-triage/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688) ![MySQL](https://img.shields.io/badge/storage-MySQL-4479A1) ![React](https://img.shields.io/badge/UI-React%2019%20%2B%20TypeScript-61DAFB)

![Ward overview](docs/screenshots/dashboard.png)

## Why

In a first-come queue a patient in cardiac arrest can wait behind a dozen sprained ankles. Sorting purely by severity fixes that but can leave minor cases waiting forever. EM-Queue ranks by severity **plus aging**, so the sickest go first and nobody is starved.

## How the triage works

Every waiting patient has a score, recomputed whenever a doctor and bed come free:

```
score = level_weight + 0.5 × minutes_waited
```

| ESI level | 1 Resuscitation | 2 Emergent | 3 Urgent | 4 Less urgent | 5 Non-urgent |
|---|---|---|---|---|---|
| Starting weight | 100 | 80 | 50 | 20 | 0 |

The highest score is seen next; ties go to whoever arrived first. Because of aging, an ESI 5 patient overtakes a brand-new ESI 1 arrival after 200 minutes, so the queue can never hold someone indefinitely.

- **Data structure:** a binary heap (`heapq`) of `(-score, arrived_at, patient_id)`. Push and pop are O(log n). Aging changes every score as time passes, so the heap is rebuilt before each assignment round in O(n log n), which is trivial at ward scale.
- **Assignment:** while a free doctor and a free bed exist and someone is waiting, the top patient is assigned to both.
- **Wait time** is measured from arrival to the moment a doctor and bed are assigned, the figure that matters clinically.
- **ESI vs. internal severity:** the engine stores `severity` 1 to 5 where 5 is most severe; the API and UI speak ESI, where 1 is most critical (`esi = 6 - severity`). The original dashboard had these reversed; that is fixed.

## Triage vs. first come, first served

The Reports page runs the same seeded Poisson stream of patients through the ward twice, once in triage order and once in arrival order, without touching the live ward.

![Comparison](docs/screenshots/reports.png)

With the defaults (8-hour shift, 8 arrivals an hour, 3 doctors, 4 beds), ESI 1 patients wait about 2 minutes under triage versus 8 in arrival order. The trade-off is visible too: low-acuity patients wait longer, and the single longest wait goes up. That is the point of triage, and the chart makes it explicit rather than hiding it.

## The dashboard

| | |
|---|---|
| ![Queue](docs/screenshots/queue.png) **Queue**: waiting room by triage level, with each patient's place in line | ![Resources](docs/screenshots/resources.png) **Resources**: beds and doctors; add or remove them and the next patient is assigned straight away |
| ![Patients](docs/screenshots/patients.png) **Patients**: everyone this shift, searchable, with discharge | ![How triage works](docs/screenshots/how-triage-works.png) **How triage works**: the formula with live weights and a two-patient sandbox |

A red banner and heartbeat trace appear whenever an ESI 1 patient is waiting. The ward clock can run on its own (1 to 10 simulated minutes per second) or be stepped by hand, and the dashboard polls the API so changes made elsewhere show up live. Dark mode is included.

![Dark mode](docs/screenshots/dashboard-dark.png)

## Architecture

```
src/
  models.py          Patient, Doctor, Bed, Event dataclasses
  priority_queue.py  Heap-based queue (triage or FIFO policy, with aging)
  store.py           In-memory store for entities and the event log
  simulator.py       Engine: tick, assign, discharge, resources, wait metrics
  db.py              MySQL persistence (snapshot after every change, restore on start)
  api.py             FastAPI app; one lock around every mutation
db/schema.sql        MySQL schema, applied and migrated on startup
frontend/            React 19 + TypeScript + Vite + Tailwind + Recharts dashboard
web/                 Original static dashboard (legacy, still works)
tests/               pytest: queue, simulator, API, MySQL persistence
```

### Storage

The engine runs in memory. When `MYSQL_HOST` is set, `src/db.py` snapshots the whole ward after every change in one transaction and restores it on startup, so a restart loses nothing (assignment and discharge times included). Without MySQL the app runs entirely in memory. `GET /api/health` reports the active mode.

| Table | Holds |
|---|---|
| `patients` | name, severity (CHECK 1–5), arrival, assignment and discharge time, status, treatment left |
| `doctors`, `beds` | resource state and current patient |
| `events` | append-only log: ARRIVAL, ASSIGNED, DISCHARGED |
| `sim_state` | the simulated clock |

## Run it

**Backend**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Optional: MySQL persistence
docker compose up -d
export MYSQL_HOST=127.0.0.1 MYSQL_USER=emqueue MYSQL_PASSWORD=change-me MYSQL_DATABASE=emqueue

uvicorn src.api:app --reload        # API docs at http://127.0.0.1:8000/docs
```

**Frontend** (second terminal)

```bash
cd frontend
npm install
npm run dev                          # http://localhost:5173
```

Set `VITE_API_BASE` in `frontend/.env` if the API is not on `http://localhost:8000`. Open Settings and add a few sample patients, then press **Run clock**.

## API

The dashboard reads everything from one endpoint and changes the ward through small, explicit ones.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/state` | Whole ward: clock, metrics, ranked queue, patients, doctors, beds, events, waits by ESI, timeline |
| POST | `/api/patients` | Admit `{name?, esi: 1-5, est_mins?}` |
| POST | `/api/patients/{id}/discharge` | Discharge a patient in treatment (409 if not) |
| POST | `/api/doctors` · DELETE `/api/doctors/{id}` | Add or remove a doctor (409 if busy) |
| POST | `/api/beds` · DELETE `/api/beds/{id}` | Add or remove a bed (409 if occupied) |
| POST | `/api/tick` | Advance simulated time `{minutes}` |
| POST | `/api/assign_next` | Re-rank and fill free doctors and beds now |
| POST | `/api/seed?n=5` | Admit random sample patients |
| POST | `/api/reset` | New shift `{doctors, beds, policy: "priority" or "fifo", seed_patients}` |
| POST | `/api/compare` | Triage vs FIFO on the same seeded arrivals `{duration_minutes, arrivals_per_hour, doctors, beds, seed}` |
| GET | `/api/health` | Storage mode |

The original endpoints used by `web/` (`/api/patient`, `/api/queue`, `/api/resources`, `/api/events`, `/api/simulate`) are kept.

## Tests

```bash
pip install -r requirements-dev.txt
pytest                               # MySQL tests skip without a database

# include MySQL (use a throwaway database; the tests wipe it)
MYSQL_HOST=127.0.0.1 MYSQL_USER=emqueue MYSQL_PASSWORD=change-me MYSQL_DATABASE=emqueue pytest
```

26 tests cover the heap ordering and aging, assignment, discharge, wait metrics, resource add and remove, the FIFO policy, the comparison endpoint, and a full save-and-restart round trip through MySQL. CI runs them against MySQL 8 and builds and lints the frontend on every push.

## Ideas for later

- Per-row writes instead of full snapshots
- Multiple wards and staff shifts
- Real arrival data (for example, hourly ED arrival curves) instead of a flat Poisson rate
