from src.simulator import Simulator


def test_critical_patient_gets_the_only_doctor_first():
    sim = Simulator(num_doctors=1, num_beds=1)
    sim.add_patient("minor", severity=1)
    sim.add_patient("critical", severity=5)
    sim.tick(minutes=0)
    assigned = sim.store.doctors[1].current_patient_id
    assert sim.store.patients[assigned].name == "critical"


def test_assignment_needs_both_doctor_and_bed():
    sim = Simulator(num_doctors=2, num_beds=1)
    for i in range(3):
        sim.add_patient(f"p{i}", severity=3)
    sim.tick(minutes=0)
    busy = [d for d in sim.store.doctors.values() if d.busy]
    assert len(busy) == 1


def test_patient_is_discharged_and_resources_freed():
    sim = Simulator(num_doctors=1, num_beds=1)
    sim.add_patient("p", severity=5)  # 15 min treatment
    sim.tick(minutes=0)
    sim.tick(minutes=20)
    assert sim.served_count == 1
    assert not sim.store.doctors[1].busy
    assert not sim.store.beds[1].occupied
