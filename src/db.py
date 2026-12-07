# src/db.py
"""
MySQL persistence for the simulator.

The simulator runs against an in-memory Store (fast, simple to reason about).
This module snapshots that state to MySQL after every API mutation and
restores it at startup, so the ward survives a server restart.

Persistence is optional: it is enabled only when MYSQL_HOST is set.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

import pymysql
from pymysql.cursors import DictCursor

from .models import Bed, Doctor, Patient, Event

log = logging.getLogger("emqueue.db")

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "db" / "schema.sql"


class MySQLRepository:
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self._cfg = dict(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=False,
        )
        self._events_saved = 0  # how many store.events are already in the DB

    @classmethod
    def from_env(cls) -> "MySQLRepository | None":
        """Build a repository from MYSQL_* env vars, or None if MYSQL_HOST is unset."""
        host = os.getenv("MYSQL_HOST")
        if not host:
            return None
        return cls(
            host=host,
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "emqueue"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "emqueue"),
        )

    def _connect(self):
        return pymysql.connect(**self._cfg)

    # ---------- schema ----------

    def init_schema(self) -> None:
        # Strip `--` comment lines first so a ';' inside a comment can't split a statement.
        sql = "\n".join(
            ln for ln in SCHEMA_PATH.read_text().splitlines() if not ln.strip().startswith("--")
        )
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                for stmt in statements:
                    cur.execute(stmt)
                # Upgrade databases created before assigned_at / discharged_at existed.
                cur.execute(
                    """SELECT COLUMN_NAME FROM information_schema.COLUMNS
                       WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'patients'"""
                )
                have = {r["COLUMN_NAME"] for r in cur.fetchall()}
                for col in ("assigned_at", "discharged_at"):
                    if col not in have:
                        cur.execute(f"ALTER TABLE patients ADD COLUMN {col} INT NULL")
            conn.commit()
        finally:
            conn.close()

    # ---------- save ----------

    def save(self, sim) -> None:
        """Write the simulator's current state to MySQL in one transaction."""
        store = sim.store
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.executemany(
                    """INSERT INTO patients
                         (id, name, severity, arrived_at, status, treatment_remaining, assigned_at, discharged_at)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                       ON DUPLICATE KEY UPDATE
                         name=VALUES(name), severity=VALUES(severity),
                         arrived_at=VALUES(arrived_at), status=VALUES(status),
                         treatment_remaining=VALUES(treatment_remaining),
                         assigned_at=VALUES(assigned_at), discharged_at=VALUES(discharged_at)""",
                    [
                        (p.id, p.name, p.severity, p.arrived_at, p.status, p.treatment_remaining,
                         p.assigned_at, p.discharged_at)
                        for p in store.patients.values()
                    ],
                )
                cur.executemany(
                    """INSERT INTO doctors (id, name, busy, current_patient_id)
                       VALUES (%s,%s,%s,%s)
                       ON DUPLICATE KEY UPDATE
                         name=VALUES(name), busy=VALUES(busy),
                         current_patient_id=VALUES(current_patient_id)""",
                    [(d.id, d.name, d.busy, d.current_patient_id) for d in store.doctors.values()],
                )
                # Doctors and beds can be removed now, so drop rows that no longer exist.
                for table, ids in (("doctors", list(store.doctors)), ("beds", list(store.beds))):
                    if ids:
                        marks = ",".join(["%s"] * len(ids))
                        cur.execute(f"DELETE FROM {table} WHERE id NOT IN ({marks})", ids)
                    else:
                        cur.execute(f"DELETE FROM {table}")
                cur.executemany(
                    """INSERT INTO beds (id, occupied, current_patient_id)
                       VALUES (%s,%s,%s)
                       ON DUPLICATE KEY UPDATE
                         occupied=VALUES(occupied),
                         current_patient_id=VALUES(current_patient_id)""",
                    [(b.id, b.occupied, b.current_patient_id) for b in store.beds.values()],
                )

                # events are append-only: insert only the ones not saved yet
                new_events = store.events[self._events_saved:]
                if new_events:
                    cur.executemany(
                        """INSERT INTO events (timestamp, event_type, patient_id, details)
                           VALUES (%s,%s,%s,%s)""",
                        [(e.timestamp, e.event_type, e.patient_id, e.details) for e in new_events],
                    )

                cur.execute(
                    """INSERT INTO sim_state
                         (id, current_time_min, total_wait_minutes, max_wait_minutes, served_count)
                       VALUES (1,%s,%s,%s,%s)
                       ON DUPLICATE KEY UPDATE
                         current_time_min=VALUES(current_time_min),
                         total_wait_minutes=VALUES(total_wait_minutes),
                         max_wait_minutes=VALUES(max_wait_minutes),
                         served_count=VALUES(served_count)""",
                    (
                        sim.current_time,
                        sim.total_wait_minutes,
                        sim.max_wait_minutes,
                        sim.served_count,
                    ),
                )
            conn.commit()
            self._events_saved = len(store.events)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ---------- load ----------

    def load(self, sim) -> bool:
        """
        Restore saved state into `sim`. Returns False if nothing has been saved yet.
        """
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM sim_state WHERE id = 1")
                state = cur.fetchone()
                if state is None:
                    return False
                cur.execute("SELECT * FROM patients ORDER BY id")
                patients = cur.fetchall()
                cur.execute("SELECT * FROM doctors ORDER BY id")
                doctors = cur.fetchall()
                cur.execute("SELECT * FROM beds ORDER BY id")
                beds = cur.fetchall()
                cur.execute("SELECT * FROM events ORDER BY id")
                events = cur.fetchall()
        finally:
            conn.close()

        store = sim.store
        store.patients.clear()
        for r in patients:
            p = Patient(
                id=r["id"], name=r["name"], severity=r["severity"],
                arrived_at=r["arrived_at"], status=r["status"],
                assigned_at=r.get("assigned_at"), discharged_at=r.get("discharged_at"),
            )
            # Patient.__post_init__ derives a default; restore the saved value.
            p.treatment_remaining = r["treatment_remaining"]
            store.patients[p.id] = p

        store.doctors = {
            r["id"]: Doctor(id=r["id"], name=r["name"], busy=bool(r["busy"]),
                            current_patient_id=r["current_patient_id"])
            for r in doctors
        }
        store.beds = {
            r["id"]: Bed(id=r["id"], occupied=bool(r["occupied"]),
                         current_patient_id=r["current_patient_id"])
            for r in beds
        }
        store.events = [
            Event(timestamp=r["timestamp"], event_type=r["event_type"],
                  patient_id=r["patient_id"], details=r["details"])
            for r in events
        ]
        store._next_patient_id = max(store.patients, default=0) + 1
        store._next_doctor_id = max(store.doctors, default=0) + 1
        store._next_bed_id = max(store.beds, default=0) + 1

        sim.current_time = state["current_time_min"]  # wait metrics are derived from the patients
        sim.queue.rebuild(store.patients, sim.current_time)

        self._events_saved = len(store.events)
        return True

    # ---------- reset ----------

    def reset(self) -> None:
        """Delete all saved simulation data (children first for the foreign key)."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                for table in ("events", "doctors", "beds", "patients", "sim_state"):
                    cur.execute(f"DELETE FROM {table}")
            conn.commit()
            self._events_saved = 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
