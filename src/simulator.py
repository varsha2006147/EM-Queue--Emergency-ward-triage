# src/simulator.py
from __future__ import annotations

from typing import Dict, List

from .models import Doctor, Patient
from .priority_queue import PatientPriorityQueue
from .store import Store


class ResourceBusy(Exception):
    """Raised when removing a doctor or bed that is treating someone."""


class Simulator:
    """
    Core simulation engine.
    - Tracks simulated time (minutes)
    - Manages arrivals, queue, assignments, discharges

    Wait time = minutes from arrival until a doctor AND a bed are assigned
    (the time a patient spends in the waiting room). Metrics are computed from
    the patients themselves, so they're always consistent and survive a restore.
    """

    def __init__(self, num_doctors: int = 3, num_beds: int = 6, policy: str = "priority"):
        self.store = Store()
        self.queue = PatientPriorityQueue(policy=policy)
        self.current_time: int = 0  # in minutes

        self.store.create_doctors(num_doctors)
        self.store.create_beds(num_beds)

    # ---------- metrics (derived, never stored separately) ----------

    def _waits(self) -> List[int]:
        return [p.assigned_at - p.arrived_at for p in self.store.patients.values() if p.assigned_at is not None]

    @property
    def total_wait_minutes(self) -> float:
        return float(sum(self._waits()))

    @property
    def max_wait_minutes(self) -> float:
        return float(max(self._waits(), default=0))

    @property
    def served_count(self) -> int:
        return sum(1 for p in self.store.patients.values() if p.status == "DISCHARGED")

    # ---------- patients ----------

    def add_patient(self, name: str, severity: int, treatment_minutes: int | None = None) -> Patient:
        """Create a patient and put them into the queue. severity: 1 (lowest) .. 5 (highest)."""
        if severity not in range(1, 6):
            raise ValueError("severity must be 1-5")
        patient = self.store.add_patient(name=name, severity=severity, arrived_at=self.current_time)
        if treatment_minutes is not None:
            patient.treatment_remaining = max(1, int(treatment_minutes))
        self.queue.push_patient(patient, self.current_time)
        return patient

    def seed_patients(self, n: int = 10) -> None:
        """Add n random patients for demo/testing."""
        import random

        for _ in range(n):
            sev = random.randint(1, 5)
            self.add_patient(name=f"Patient_{self.store._next_patient_id}", severity=sev)

    def discharge(self, patient_id: int) -> Patient:
        """Discharge a patient early (e.g. the doctor finished sooner than estimated)."""
        patient = self.store.patients.get(patient_id)
        if patient is None:
            raise KeyError(patient_id)
        if patient.status != "IN_TREATMENT":
            raise ValueError("Only a patient in treatment can be discharged")
        doc = next(d for d in self.store.doctors.values() if d.current_patient_id == patient_id)
        self._discharge_patient(doc.id, patient)
        self.assign_now()  # the freed doctor and bed go straight to the next patient
        return patient

    # ---------- resources ----------

    def add_doctor(self, name: str | None = None) -> Doctor:
        doc = self.store.add_doctor(name)
        self.assign_now()
        return doc

    def remove_doctor(self, doctor_id: int) -> None:
        doc = self.store.doctors.get(doctor_id)
        if doc is None:
            raise KeyError(doctor_id)
        if doc.busy:
            raise ResourceBusy("This doctor is treating a patient. Discharge the patient first.")
        del self.store.doctors[doctor_id]

    def add_bed(self):
        bed = self.store.add_bed()
        self.assign_now()
        return bed

    def remove_bed(self, bed_id: int) -> None:
        bed = self.store.beds.get(bed_id)
        if bed is None:
            raise KeyError(bed_id)
        if bed.occupied:
            raise ResourceBusy("This bed is occupied. Discharge the patient first.")
        del self.store.beds[bed_id]

    # ---------- time ----------

    def tick(self, minutes: int = 1) -> None:
        """Advance simulation time and update treatment + assignments."""
        self.current_time += minutes

        # 1) Update treatment time for patients currently in treatment
        for doc in list(self.store.doctors.values()):
            if not doc.busy or doc.current_patient_id is None:
                continue
            patient = self.store.patients[doc.current_patient_id]
            patient.treatment_remaining -= minutes
            if patient.treatment_remaining <= 0:
                self._discharge_patient(doc_id=doc.id, patient=patient)

        # 2) + 3) Re-rank with aging, then fill free doctor + bed pairs
        self.assign_now()

    def assign_now(self) -> None:
        """Re-rank the queue at the current time (aging) and assign whoever is next."""
        self.queue.rebuild(self.store.patients, self.current_time)
        self._assign_waiting_patients()

    # ---------- snapshots ----------

    def get_queue_snapshot(self) -> List[dict]:
        """Queued patients in priority order."""
        return self.queue.get_ordered_snapshot(patients=self.store.patients, current_time=self.current_time)

    def get_resources_snapshot(self) -> Dict[str, list]:
        """Doctors and beds, plus basic metrics."""
        docs = [
            {"id": d.id, "name": d.name, "busy": d.busy, "current_patient_id": d.current_patient_id}
            for d in self.store.doctors.values()
        ]
        beds = [
            {"id": b.id, "occupied": b.occupied, "current_patient_id": b.current_patient_id}
            for b in self.store.beds.values()
        ]
        waits = self._waits()
        return {
            "doctors": docs,
            "beds": beds,
            "metrics": {
                "avg_wait": round(sum(waits) / len(waits), 2) if waits else 0.0,
                "max_wait": round(self.max_wait_minutes, 2),
                "served_count": self.served_count,
                "current_time": self.current_time,
            },
        }

    def wait_stats_by_esi(self) -> Dict[int, dict]:
        """Average and maximum wait per ESI level, over every patient who has been seen."""
        out = {}
        for esi in range(1, 6):
            waits = [p.assigned_at - p.arrived_at for p in self.store.patients.values()
                     if p.assigned_at is not None and p.esi == esi]
            out[esi] = {
                "seen": len(waits),
                "avg_wait": round(sum(waits) / len(waits), 2) if waits else None,
                "max_wait": max(waits) if waits else None,
            }
        return out

    # ---------- internal helpers ----------

    def _assign_waiting_patients(self) -> None:
        """While we have free doctors & beds and patients in queue, assign patients."""
        while True:
            did = self.store.find_free_doctor_id()
            bid = self.store.find_free_bed_id()
            if did is None or bid is None or self.queue.is_empty():
                break
            pid = self.queue.pop_next_patient_id()
            if pid is None:
                break

            patient = self.store.patients[pid]
            patient.status = "IN_TREATMENT"
            patient.assigned_at = self.current_time

            doc = self.store.doctors[did]
            bed = self.store.beds[bid]
            doc.busy, doc.current_patient_id = True, pid
            bed.occupied, bed.current_patient_id = True, pid

            self.store.add_event(
                timestamp=self.current_time,
                event_type="ASSIGNED",
                patient_id=pid,
                details=f"Doctor {did}, Bed {bid}",
            )

    def _discharge_patient(self, doc_id: int, patient: Patient) -> None:
        """Discharge patient and free their doctor & bed."""
        patient.status = "DISCHARGED"
        patient.discharged_at = self.current_time
        patient.treatment_remaining = 0

        doc = self.store.doctors[doc_id]
        doc.busy = False
        doc.current_patient_id = None

        for bed in self.store.beds.values():
            if bed.current_patient_id == patient.id:
                bed.occupied = False
                bed.current_patient_id = None
                break

        self.store.add_event(
            timestamp=self.current_time,
            event_type="DISCHARGED",
            patient_id=patient.id,
            details=f"Discharged from Doctor {doc_id}",
        )
