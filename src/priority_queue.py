import heapq
from typing import Dict, List, Tuple
from .models import Patient


class PatientPriorityQueue:
    """
    A simple priority queue for patients using a binary heap.

    Priority is based on:
      - severity weight (higher severity → higher base priority)
      - aging: more waiting time (minutes) → higher priority (optional)
    """

    def __init__(self, enable_aging: bool = True):
        # internal heap stores tuples: (-priority, arrived_at, patient_id)
        self._heap: List[Tuple[float, int, int]] = []
        self._ids_in_queue: set[int] = set()

        # Tunable weights
        self.severity_weights = {
            1: 0,
            2: 20,
            3: 50,
            4: 80,
            5: 100,
        }
        self.aging_coef = 0.5  # points per minute of waiting

        # toggle for aging (True = aging applied)
        self.enable_aging = enable_aging

    def set_aging(self, enabled: bool) -> None:
        """Enable/disable aging for future priority computations."""
        self.enable_aging = bool(enabled)

    def _compute_priority(self, patient: Patient, current_time: int) -> float:
        base = self.severity_weights.get(patient.severity, 0)
        if not self.enable_aging:
            waited = 0
        else:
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

    def is_empty(self) -> bool:
        return not self._heap

    def get_ordered_snapshot(
        self, patients: Dict[int, Patient], current_time: int
    ) -> list[dict]:
        """
        Return a list of patients in priority order (for debugging / UI).
        """
        entries: List[Tuple[float, int, int]] = []
        for p in patients.values():
            if p.status == "QUEUED":
                prio = self._compute_priority(p, current_time)
                entries.append((prio, p.arrived_at, p.id))

        entries.sort(key=lambda x: (-x[0], x[1]))

        result = []
        for prio, _arr, pid in entries:
            p = patients[pid]
            result.append(
                {
                    "id": p.id,
                    "name": p.name,
                    "severity": p.severity,
                    "status": p.status,
                    "priority": round(prio, 2),
                }
            )
        return result
