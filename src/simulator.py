# src/simulator.py
from __future__ import annotations

from typing import List, Dict
from .store import Store
from .priority_queue import PatientPriorityQueue
from .models import Patient


class Simulator:
    """
    Core simulation engine.
    - Tracks simulated time (minutes)
    - Manages arrivals, queue, assignments, discharges
    """

    def __init__(self, num_doctors: int = 3, num_beds: int = 6):
        self.store = Store()
        self.queue = PatientPriorityQueue()
        self.current_time: int = 0  # in minutes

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
        """
        patient = self.store.add_patient(name=name, severity=severity, arrived_at=self.current_time)
        # add to priority queue
        self.queue.push_patient(patient, self.current_time)
        return patient

    def seed_patients(self, n: int = 10) -> None:
        """
        Add n random patients for demo/testing.
        """
        import random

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

    def get_queue_snapshot(self) -> List[dict]:
        """
        Returns ordered info for queued patients (for prints / future UI).
        """
        return self.queue.get_ordered_snapshot(
            patients=self.store.patients, current_time=self.current_time
        )

    def get_resources_snapshot(self) -> Dict[str, list]:
        """
        Simple view of doctors and beds, plus basic metrics.
        """
        docs = []
        for d in self.store.doctors.values():
            docs.append(
                {
                    "id": d.id,
                    "name": d.name,
                    "busy": d.busy,
                    "current_patient_id": d.current_patient_id,
                }
            )

        beds = []
        for b in self.store.beds.values():
            beds.append(
                {
                    "id": b.id,
                    "occupied": b.occupied,
                    "current_patient_id": b.current_patient_id,
                }
            )

        avg_wait = self.total_wait_minutes / self.served_count if self.served_count else 0.0

        return {
            "doctors": docs,
            "beds": beds,
            "metrics": {
                "avg_wait": round(avg_wait, 2),
                "max_wait": round(self.max_wait_minutes, 2),
                "served_count": self.served_count,
                "current_time": self.current_time,
            },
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
        # waiting time = time from arrival to now, minus treatment time (approx)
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
