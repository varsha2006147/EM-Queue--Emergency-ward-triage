# src/priority_queue.py
import heapq
from typing import Dict, List, Tuple
from .models import Patient


class PatientPriorityQueue:
    """
    A simple priority queue for patients using a binary heap.

    Priority is based on:
      - severity weight (higher severity → higher base priority)
      - aging: more waiting time (minutes) → higher priority
    """

    def __init__(self, policy: str = "priority"):
        """policy="priority": severity + aging (the triage model).
        policy="fifo": first come, first served, for comparison (every weight is 0,
        so aging alone orders the queue, i.e. by arrival time)."""
        if policy not in ("priority", "fifo"):
            raise ValueError("policy must be 'priority' or 'fifo'")
        self.policy = policy
        # internal heap stores tuples: (-priority, arrived_at, patient_id)
        self._heap: List[Tuple[float, int, int]] = []
        # set of patient IDs currently in the queue
        self._ids_in_queue: set[int] = set()

        # Tunable weights
        self.severity_weights = {
            1: 0,
            2: 20,
            3: 50,
            4: 80,
            5: 100,
        } if policy == "priority" else {s: 0 for s in range(1, 6)}
        self.aging_coef = 0.5  # points per minute of waiting

    def _compute_priority(self, patient: Patient, current_time: int) -> float:
        base = self.severity_weights.get(patient.severity, 0)
        waited = max(0, current_time - patient.arrived_at)
        return base + self.aging_coef * waited

    def rebuild(self, patients: Dict[int, Patient], current_time: int) -> None:
        """
        Rebuild the heap from scratch based on current_time.
        Simpler to reason about, fine for small project scale.
        """
        self._heap.clear()
        self._ids_in_queue.clear()

        for p in patients.values():
            if p.status == "QUEUED":
                prio = self._compute_priority(p, current_time)
                entry = (-prio, p.arrived_at, p.id)
                heapq.heappush(self._heap, entry)
                self._ids_in_queue.add(p.id)

    def push_patient(self, patient: Patient, current_time: int) -> None:
        """
        Add a new patient to the queue.
        We assume patient.status == "QUEUED".
        """
        prio = self._compute_priority(patient, current_time)
        entry = (-prio, patient.arrived_at, patient.id)
        heapq.heappush(self._heap, entry)
        self._ids_in_queue.add(patient.id)

    def pop_next_patient_id(self) -> int | None:
        """
        Pop the highest-priority patient id from the queue.
        Returns None if the queue is empty.
        """
        while self._heap:
            _neg_prio, _arrived_at, pid = heapq.heappop(self._heap)
            if pid in self._ids_in_queue:
                self._ids_in_queue.remove(pid)
                return pid
        return None

    def count(self) -> int:
        return len(self._ids_in_queue)

    def is_empty(self) -> bool:
        # The set, not the heap: the heap can still hold stale entries for patients
        # that were already popped (they're skipped lazily in pop_next_patient_id).
        return not self._ids_in_queue

    def get_ordered_snapshot(
        self, patients: Dict[int, Patient], current_time: int
    ) -> list[dict]:
        """
        Return a list of patients in priority order (for debugging / UI).
        """
        # Recompute priorities (read-only) without changing heap
        entries: List[Tuple[float, int, int]] = []
        for p in patients.values():
            if p.status == "QUEUED":
                prio = self._compute_priority(p, current_time)
                entries.append((prio, p.arrived_at, p.id))

        # Sort by priority desc, then earlier arrival
        entries.sort(key=lambda x: (-x[0], x[1]))

        result = []
        for prio, _arr, pid in entries:
            p = patients[pid]
            result.append(
                {
                    "id": p.id,
                    "name": p.name,
                    "severity": p.severity,
                    "esi": p.esi,
                    "status": p.status,
                    "priority": round(prio, 2),
                    "waited": max(0, current_time - p.arrived_at),
                    "arrived_at": p.arrived_at,
                }
            )
        return result
