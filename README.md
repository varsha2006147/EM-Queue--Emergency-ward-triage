# EM-Queue — Emergency Ward Triage Simulator

A discrete-time simulator and web dashboard for emergency-ward triage. Instead of treating patients first-come-first-served (FIFO), EM-Queue ranks them with a **priority queue** that combines clinical severity with waiting time, then assigns the next patient whenever a doctor **and** a bed are both free.

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688) ![MySQL](https://img.shields.io/badge/storage-MySQL-4479A1) ![tests](https://img.shields.io/badge/tests-pytest-informational)

<!-- TODO: add a screenshot or GIF of the dashboard here, e.g. docs/dashboard.png -->

## Why

In a FIFO queue a critical patient can wait behind a dozen minor cases. A pure severity queue fixes that but can starve low-severity patients forever. EM-Queue uses severity plus **aging**, so urgent cases go first and no one waits indefinitely.

## How the triage works

Each queued patient gets a priority score:

```
priority = severity_weight[severity] + aging_coef * minutes_waited
```

| Severity | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Weight | 0 | 20 | 50 | 80 | 100 |

`aging_coef` is 0.5 points per minute, so a severity-1 patient who has waited 40 minutes outranks a fresh severity-2 arrival. Both values are tunable in `src/priority_queue.py`.

- **Data structure:** a binary min-heap (`heapq`) storing `(-priority, arrived_at, patient_id)`. Ties go to the earlier arrival.
- **Complexity:** push and pop are O(log n). Because aging changes every priority as time passes, the heap is rebuilt each simulation tick in O(n log n), which is fine at ward scale.
- **Assignment:** each tick, while a free doctor **and** a free bed exist and the queue is non-empty, the top patient is popped and assigned. Treatment time shrinks with severity (more severe means shorter in this model).
- **Metrics:** average and maximum wait, patients served, and current simulated time.

## Architecture

```
src/
  models.py          Patient, Doctor, Bed, Event dataclasses
  priority_queue.py  Heap-based PatientPriorityQueue (severity + aging)
  store.py           In-memory store for entities and the event log
  simulator.py       Simulation engine: tick, assign, discharge, metrics
  db.py              MySQL persistence (save / load / reset)
  api.py             FastAPI REST layer over a shared Simulator
  simulator_cli.py   Terminal demo of the simulator
db/schema.sql        MySQL schema (applied automatically on startup)
web/                 Static dashboard (HTML/CSS/vanilla JS)
tests/               pytest suite: queue, simulator, API, MySQL
```

## Storage

The simulation engine runs against an in-memory `Store` for speed and simplicity. When MySQL is configured, `src/db.py` **snapshots the full state after every API mutation** (add patient, tick, assign, seed, reset) in a single transaction, and **restores it on startup**, so the ward survives a server restart.

| Table | Holds |
|---|---|
| `patients` | id, name, severity (CHECK 1–5), arrival time, status, treatment remaining |
| `doctors`, `beds` | resource state and which patient each is attached to |
| `events` | append-only audit log (ARRIVAL / ASSIGNED / DISCHARGED), FK to `patients` |
| `sim_state` | single row: simulated clock and wait-time metrics |

Persistence is **optional**. If `MYSQL_HOST` is not set, the app runs fully in memory exactly as before. `GET /api/health` reports which mode is active.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. (Optional) start MySQL and point the API at it
docker compose up -d
export MYSQL_HOST=127.0.0.1 MYSQL_USER=emqueue MYSQL_PASSWORD=change-me MYSQL_DATABASE=emqueue
# skip this step to run in-memory with no database

# 2. Start the API (docs at http://127.0.0.1:8000/docs)
uvicorn src.api:app --reload

# 3. Serve the dashboard in a second terminal
cd web && python -m http.server 5500
# open http://127.0.0.1:5500
```

Or try the simulator without the web UI: `python -m src.simulator_cli`

The dashboard talks to the API at the URL set in `web/config.js`.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/patient` | Register a patient (`triage_ui` 1 = most critical, or `severity` 1–5) |
| POST | `/api/seed?n=5` | Add random demo patients |
| GET | `/api/health` | Shows the active storage backend (`mysql` or `memory`) |
| GET | `/api/queue` | Queue in priority order |
| GET | `/api/resources` | Doctors, beds, patients, metrics |
| POST | `/api/tick` | Advance simulated time (`minutes`) |
| POST | `/api/assign_next` | Run assignment immediately |
| GET | `/api/events` | Arrival / assignment / discharge log |
| POST | `/api/simulate` | Run a Poisson-arrival simulation and return metrics |
| POST | `/api/reset` | Reset the simulation (and clear MySQL data) |

## Tests

```bash
pip install -r requirements-dev.txt
pytest                      # MySQL tests are skipped without a database

# include the MySQL tests (use a throwaway database; the tests wipe its tables)
MYSQL_HOST=127.0.0.1 MYSQL_USER=emqueue MYSQL_PASSWORD=change-me MYSQL_DATABASE=emqueue pytest
```

## Roadmap

- Write-through per-row persistence instead of full snapshots, and query-based metrics
- Frontend rebuild in React + Tailwind
- Compare FIFO vs priority-queue wait times in the dashboard
