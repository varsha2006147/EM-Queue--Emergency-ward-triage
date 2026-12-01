from src.models import Patient
from src.priority_queue import PatientPriorityQueue


def make(pid, severity, arrived_at=0):
    return Patient(id=pid, name=f"P{pid}", severity=severity, arrived_at=arrived_at)


def test_higher_severity_is_served_first():
    pq = PatientPriorityQueue()
    pq.push_patient(make(1, severity=2), current_time=0)
    pq.push_patient(make(2, severity=5), current_time=0)
    pq.push_patient(make(3, severity=3), current_time=0)
    assert [pq.pop_next_patient_id() for _ in range(3)] == [2, 3, 1]


def test_equal_priority_is_first_come_first_served():
    pq = PatientPriorityQueue()
    pq.push_patient(make(1, severity=3, arrived_at=0), current_time=0)
    pq.push_patient(make(2, severity=3, arrived_at=0), current_time=0)
    assert pq.pop_next_patient_id() == 1


def test_aging_lets_a_long_waiting_patient_overtake():
    # severity 1 = 0 pts, severity 2 = 20 pts, aging = 0.5 pts/min
    patients = {1: make(1, severity=1, arrived_at=0), 2: make(2, severity=2, arrived_at=100)}
    pq = PatientPriorityQueue()
    pq.rebuild(patients, current_time=100)  # P1: 50 pts, P2: 20 pts
    assert pq.pop_next_patient_id() == 1


def test_empty_queue_returns_none():
    pq = PatientPriorityQueue()
    assert pq.is_empty()
    assert pq.pop_next_patient_id() is None
