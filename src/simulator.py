from __future__ import annotations

import random
from typing import List, Dict, Optional
from .store import Store
from .priority_queue import PatientPriorityQueue
from .models import Patient, Doctor, Bed, Event


class Simulator:
    """
    Core simulation engine.
    - Tracks simulated time (minutes)
    - Manages arrivals, queue, assignments, discharges
    """

    def __init__(self, num_doctors: int = 3, num_beds: int = 6, enable_aging: bool = True):
        self.current_time = 0  # in minutes
        self.store = Store()
        self.queue = PatientPriorityQueue(enable_aging=enable_aging)
        self.next_patient_id: int = 1

        # metrics
        self.total_wait_minutes: float = 0.0
        self.max_wait_minutes: float = 0.0
        self.served_count: int = 0

        # setup resources
        self.store.create_doctors(num_doctors)
        self.store.create_beds(num_beds)

    # ---------- public API ----------

    def add_patient(self, name: str, severity: int) -> Patient:
        """
        Create a patient and put them into the queue.
        Returns the Patient object.
        """
        patient = self.store.add_patient(name=name, severity=severity, arrived_at=self.current_time)
        self.next_patient_id = self.store._next_patient_id
        self.queue.push_patient(patient, self.current_time)
        return patient

    def seed_patients(self, n: int = 10) -> None:
        """
        Add n random patients for demo/testing.
        """
        for _ in range(n):
            sev = random.randint(1, 5)
            name = f"Patient_{self.store._next_patient_id}"
            self.add_patient(name=name, severity=sev)

    def tick(self, minutes: int = 1) -> None:
        """
        Advance simulation time and update treatment + assignments.
        """
        self.current_time += minutes

        # 1) Update treatment time for patients currently in treatment
        for doc in self.store.doctors.values():
            if not doc.busy or doc.current_patient_id is None:
                continue
            pid = doc.current_patient_id
            patient = self.store.patients[pid]
            patient.treatment_remaining -= minutes
            if patient.treatment_remaining <= 0:
                self._discharge_patient(doc_id=doc.id, patient=patient)

        # 2) Rebuild queue priorities based on new time (aging)
        self.queue.rebuild(self.store.patients, self.current_time)

        # 3) Assign waiting patients to any free doctor + bed
        self._assign_waiting_patients()

    # ---------- helper methods for Person B / API ----------

    def get_all_patients(self) -> List[dict]:
        """Return list of all patients with details."""
        return [self._patient_to_dict(p) for p in self.store.patients.values()]

    def get_patient(self, pid: int) -> Optional[dict]:
        """Return one patient or None."""
        p = self.store.patients.get(pid)
        return self._patient_to_dict(p) if p else None

    def clear_all(self) -> None:
        """Reset patients, events, doctors and beds but keep configuration."""
        self.store = Store()
        # re-create doctors and beds using previous counts
        # estimate counts from existing doctor IDs if present; else default
        # For simplicity, re-create with the previous counts if present:
        # We'll use 3 doctors & 6 beds as defaults
        self.store.create_doctors(3)
        self.store.create_beds(6)
        # clear metrics and queue
        self.queue = PatientPriorityQueue(enable_aging=self.queue.enable_aging)
        self.current_time = 0
        self.total_wait_minutes = 0.0
        self.max_wait_minutes = 0.0
        self.served_count = 0
        self.next_patient_id = 1

    def get_event_log(self) -> List[dict]:
        """Return sorted events by timestamp."""
        events = sorted(self.store.events, key=lambda e: e.timestamp)
        return [{"timestamp": e.timestamp, "type": e.event_type, "patient_id": e.patient_id, "details": e.details} for e in events]

    def set_aging(self, enabled: bool) -> None:
        """Enable or disable aging in the priority queue."""
        self.queue.set_aging(enabled)

    def reset(self, num_doctors: int = 3, num_beds: int = 6) -> None:
        """Reset entire simulator to fresh state with same parameters."""
        # Re-initialize by creating a brand new Simulator object in-place:
        self.__init__(num_doctors=num_doctors, num_beds=num_beds, enable_aging=self.queue.enable_aging)

    # ---------- UI snapshot helpers for Person C ----------

    def get_stats(self) -> dict:
        avg = self.total_wait_minutes / self.served_count if self.served_count else 0.0
        queue_count = sum(1 for p in self.store.patients.values() if p.status == "QUEUED")
        return {
            "current_time": self.current_time,
            "queue_count": queue_count,
            "treated_count": self.served_count,
            "avg_wait": round(avg, 2),
            "max_wait": round(self.max_wait_minutes, 2),
        }
    
        # --- Backwards-compatible helpers used by simulator_cli.py ---

    def get_queue_snapshot(self) -> list[dict]:
        """
        Backwards-compatible wrapper used by the CLI.
        Returns queued patients in priority order (same shape as earlier version).
        """
        return self.queue.get_ordered_snapshot(self.store.patients, self.current_time)

    def get_resources_snapshot(self) -> dict:
        """
        Backwards-compatible wrapper used by the CLI.
        Returns doctors, beds and basic metrics similar to older interface.
        """
        doctors = [
            {
                "id": d.id,
                "name": d.name,
                "busy": d.busy,
                "current_patient_id": d.current_patient_id,
            }
            for d in self.store.doctors.values()
        ]
        beds = [
            {
                "id": b.id,
                "occupied": b.occupied,
                "current_patient_id": b.current_patient_id,
            }
            for b in self.store.beds.values()
        ]
        metrics = {
            "avg_wait": round(self.total_wait_minutes / self.served_count, 2) if self.served_count else 0.0,
            "max_wait": round(self.max_wait_minutes, 2),
            "served_count": self.served_count,
            "current_time": self.current_time,
        }
        return {"doctors": doctors, "beds": beds, "metrics": metrics}


    def get_live_dashboard(self) -> dict:
        """
        Return everything the UI needs in one call:
        {
            "time": current_time,
            "doctors": [...],
            "beds": [...],
            "queue": [...],
            "metrics": {...}
        }
        """
        doctors = [
            {
                "id": d.id,
                "name": d.name,
                "busy": d.busy,
                "current_patient_id": d.current_patient_id,
            }
            for d in self.store.doctors.values()
        ]
        beds = [
            {
                "id": b.id,
                "occupied": b.occupied,
                "current_patient_id": b.current_patient_id,
            }
            for b in self.store.beds.values()
        ]
        queue = self.queue.get_ordered_snapshot(self.store.patients, self.current_time)
        metrics = {
            "avg_wait": round(self.total_wait_minutes / self.served_count, 2) if self.served_count else 0.0,
            "max_wait": round(self.max_wait_minutes, 2),
            "served_count": self.served_count,
        }
        return {
            "time": self.current_time,
            "doctors": doctors,
            "beds": beds,
            "queue": queue,
            "metrics": metrics,
        }

    # ---------- internal helpers ----------

    def _assign_waiting_patients(self) -> None:
        """
        While we have free doctors & beds and patients in queue,
        assign patients to resources.
        """
        while True:
            did = self.store.find_free_doctor_id()
            bid = self.store.find_free_bed_id()
            if did is None or bid is None:
                break
            if self.queue.is_empty():
                break

            pid = self.queue.pop_next_patient_id()
            if pid is None:
                break

            patient = self.store.patients[pid]
            patient.status = "IN_TREATMENT"

            doc = self.store.doctors[did]
            bed = self.store.beds[bid]

            doc.busy = True
            doc.current_patient_id = pid
            bed.occupied = True
            bed.current_patient_id = pid

            self.store.add_event(
                timestamp=self.current_time,
                event_type="ASSIGNED",
                patient_id=pid,
                details=f"Doctor {did}, Bed {bid}",
            )

    def _discharge_patient(self, doc_id: int, patient: Patient) -> None:
        """
        Helper: discharge patient, free doctor & bed, update metrics.
        """
        patient.status = "DISCHARGED"
        waited = max(0, self.current_time - patient.arrived_at)
        self.total_wait_minutes += waited
        self.max_wait_minutes = max(self.max_wait_minutes, waited)
        self.served_count += 1

        # free doctor
        doc = self.store.doctors[doc_id]
        doc.busy = False
        doc.current_patient_id = None

        # free bed associated with this patient
        for bed in self.store.beds.values():
            if bed.current_patient_id == patient.id:
                bed.occupied = False
                bed.current_patient_id = None
                break

        # event
        self.store.add_event(
            timestamp=self.current_time,
            event_type="DISCHARGED",
            patient_id=patient.id,
            details=f"Discharged from Doctor {doc_id}",
        )

    # ---------- small conversion helpers ----------

    def _patient_to_dict(self, p: Optional[Patient]) -> Optional[dict]:
        if not p:
            return None
        return {
            "id": p.id,
            "name": p.name,
            "severity": p.severity,
            "arrived_at": p.arrived_at,
            "status": p.status,
            "treatment_remaining": p.treatment_remaining,
        }
