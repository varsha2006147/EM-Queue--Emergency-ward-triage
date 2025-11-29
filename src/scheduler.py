from .store import Store
from .priority_queue import PatientPriorityQueue
from .models import Event


class Scheduler:
    def __init__(self, store: Store, pq: PatientPriorityQueue) -> None:
        self.store = store
        self.pq = pq

        # Simple metrics
        self.total_wait_time = 0  # in minutes
        self.served_count = 0
        self.max_wait_time = 0

    def enqueue_patient(self, patient_id: int) -> None:
        patient = self.store.get_patient(patient_id)
        if not patient:
            return
        self.pq.push(patient_id=patient.id, severity=patient.severity, arrived_at=patient.arrived_at)

    def try_assign(self, current_time: int) -> None:
        """
        While there is a free doctor and bed, assign top patient from queue.
        """
        while True:
            doctor_id = self.store.get_free_doctor_id()
            bed_id = self.store.get_free_bed_id()
            if doctor_id is None or bed_id is None or len(self.pq) == 0:
                break

            patient_id = self.pq.pop()
            if patient_id is None:
                break

            patient = self.store.get_patient(patient_id)
            if not patient or patient.status != "QUEUED":
                continue  # Skip invalid

            # Assign
            doctor = self.store.doctors[doctor_id]
            bed = self.store.beds[bed_id]

            doctor.busy = True
            doctor.current_patient_id = patient_id
            bed.occupied = True
            bed.current_patient_id = patient_id

            patient.status = "IN_TREATMENT"

            self.store.add_event(
                Event(
                    timestamp=current_time,
                    type="ASSIGNED",
                    description=f"Patient {patient_id} assigned to Doctor {doctor_id}, Bed {bed_id}",
                )
            )

    def update_treatments(self, delta_minutes: int, current_time: int) -> None:
        """
        Decrease treatment_remaining for patients in treatment.
        When it becomes <= 0, discharge them.
        """
        for doctor in self.store.doctors.values():
            if not doctor.busy or doctor.current_patient_id is None:
                continue

            patient = self.store.get_patient(doctor.current_patient_id)
            if not patient:
                continue

            patient.treatment_remaining -= delta_minutes
            if patient.treatment_remaining <= 0:
                # Discharge
                patient.status = "DISCHARGED"

                # metrics: simple wait time = (start - arrived_at) approx
                wait_time = max(0, current_time - patient.arrived_at)
                self.total_wait_time += wait_time
                self.served_count += 1
                self.max_wait_time = max(self.max_wait_time, wait_time)

                # free doctor & bed
                doctor.busy = False
                doctor.current_patient_id = None

                for bed in self.store.beds.values():
                    if bed.current_patient_id == patient.id:
                        bed.occupied = False
                        bed.current_patient_id = None
                        break

                self.store.add_event(
                    Event(
                        timestamp=current_time,
                        type="DISCHARGED",
                        description=f"Patient {patient.id} discharged",
                    )
                )

    def get_metrics(self) -> dict:
        avg_wait = self.total_wait_time / self.served_count if self.served_count else 0
        return {
            "avg_wait_time": avg_wait,
            "max_wait_time": self.max_wait_time,
            "served_count": self.served_count,
        }
