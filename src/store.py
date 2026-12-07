# src/store.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List
from .models import Patient, Doctor, Bed, Event


@dataclass
class Store:
    """
    In-memory store for all entities and events.
    """

    patients: Dict[int, Patient] = field(default_factory=dict)
    doctors: Dict[int, Doctor] = field(default_factory=dict)
    beds: Dict[int, Bed] = field(default_factory=dict)
    events: List[Event] = field(default_factory=list)

    _next_patient_id: int = 1
    _next_doctor_id: int = 1
    _next_bed_id: int = 1

    # ---------- Doctor / Bed setup ----------

    def create_doctors(self, count: int) -> None:
        for _ in range(count):
            self.add_doctor()

    def create_beds(self, count: int) -> None:
        for _ in range(count):
            self.add_bed()

    def add_doctor(self, name: str | None = None) -> Doctor:
        did = self._next_doctor_id
        self._next_doctor_id += 1
        self.doctors[did] = Doctor(id=did, name=name or f"Dr_{did}")
        return self.doctors[did]

    def add_bed(self) -> Bed:
        bid = self._next_bed_id
        self._next_bed_id += 1
        self.beds[bid] = Bed(id=bid)
        return self.beds[bid]

    # ---------- Patients & events ----------

    def add_patient(self, name: str, severity: int, arrived_at: int) -> Patient:
        pid = self._next_patient_id
        self._next_patient_id += 1

        patient = Patient(id=pid, name=name, severity=severity, arrived_at=arrived_at)
        self.patients[pid] = patient

        self.events.append(
            Event(timestamp=arrived_at, event_type="ARRIVAL", patient_id=pid)
        )
        return patient

    def add_event(self, timestamp: int, event_type: str, patient_id: int, details: str = "") -> None:
        self.events.append(
            Event(timestamp=timestamp, event_type=event_type, patient_id=patient_id, details=details)
        )

    # ---------- Helpers to find free resources ----------

    def find_free_doctor_id(self) -> int | None:
        for did, doc in self.doctors.items():
            if not doc.busy:
                return did
        return None

    def find_free_bed_id(self) -> int | None:
        for bid, bed in self.beds.items():
            if not bed.occupied:
                return bid
        return None
