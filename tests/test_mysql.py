"""
MySQL persistence tests. Skipped unless MYSQL_HOST is set, e.g.:

    MYSQL_HOST=127.0.0.1 MYSQL_USER=emqueue MYSQL_PASSWORD=emqueue MYSQL_DATABASE=emqueue pytest
"""
import os

import pytest

from src.simulator import Simulator

pytestmark = pytest.mark.skipif(
    not os.getenv("MYSQL_HOST"), reason="MYSQL_HOST not set; skipping MySQL tests"
)


@pytest.fixture
def repo():
    from src.db import MySQLRepository

    r = MySQLRepository.from_env()
    r.init_schema()
    r.reset()
    yield r
    r.reset()


def test_save_then_load_restores_state(repo):
    sim = Simulator(num_doctors=2, num_beds=3)
    sim.add_patient("critical", severity=5)
    sim.add_patient("minor", severity=1)
    sim.add_patient("waiting", severity=2)
    sim.tick(minutes=0)
    sim.tick(minutes=20)  # discharges the critical patient (15 min)
    repo.save(sim)

    restored = Simulator(num_doctors=4, num_beds=6)  # different defaults on purpose
    assert repo.load(restored) is True

    assert restored.current_time == sim.current_time
    assert restored.served_count == sim.served_count
    assert len(restored.store.doctors) == 2 and len(restored.store.beds) == 3
    assert {p.id: (p.name, p.status, p.treatment_remaining) for p in restored.store.patients.values()} == {
        p.id: (p.name, p.status, p.treatment_remaining) for p in sim.store.patients.values()
    }
    assert len(restored.store.events) == len(sim.store.events)
    assert restored.get_queue_snapshot() == sim.get_queue_snapshot()


def test_restored_simulator_keeps_running_and_ids_do_not_collide(repo):
    sim = Simulator(num_doctors=1, num_beds=1)
    sim.add_patient("a", severity=3)
    repo.save(sim)

    restored = Simulator()
    repo.load(restored)
    new = restored.add_patient("b", severity=4)
    assert new.id == 2
    restored.tick(minutes=1)
    repo.save(restored)  # must not raise on duplicate ids


def test_events_are_appended_not_duplicated(repo):
    sim = Simulator(num_doctors=1, num_beds=1)
    sim.add_patient("a", severity=3)
    repo.save(sim)
    repo.save(sim)
    sim.tick(minutes=1)
    repo.save(sim)

    fresh = Simulator()
    repo.load(fresh)
    assert len(fresh.store.events) == len(sim.store.events)


def test_load_returns_false_when_empty(repo):
    assert repo.load(Simulator()) is False


def test_wait_times_and_removed_resources_survive_a_restart(repo):
    sim = Simulator(num_doctors=2, num_beds=2)
    sim.add_patient("a", severity=3)
    sim.tick(minutes=5)  # a is assigned at minute 0... then a second patient waits 5 minutes
    sim.add_patient("b", severity=3)
    sim.remove_bed(2) if not sim.store.beds[2].occupied else None
    sim.add_doctor("Dr Extra")
    repo.save(sim)

    restored = Simulator(num_doctors=0, num_beds=0)
    assert repo.load(restored)
    assert {p.name: p.assigned_at for p in restored.store.patients.values()} == {
        p.name: p.assigned_at for p in sim.store.patients.values()
    }
    assert set(restored.store.beds) == set(sim.store.beds)
    assert set(restored.store.doctors) == set(sim.store.doctors)
    assert restored.max_wait_minutes == sim.max_wait_minutes
