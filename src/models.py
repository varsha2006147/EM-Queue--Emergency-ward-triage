# src/models.py
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Patient:
    id: int
    name: str
    severity: int  # 1 (lowest) to 5 (highest)
    arrived_at: int  # simulated time in minutes
    status: str = "QUEUED"  # QUEUED | IN_TREATMENT | DISCHARGED
    treatment_remaining: int = 0  # in minutes
    assigned_at: Optional[int] = None  # when a doctor and bed were assigned (wait ends here)
    discharged_at: Optional[int] = None

    @property
    def esi(self) -> int:
        """Emergency Severity Index as clinicians use it: 1 = most critical, 5 = least.
        Internally `severity` runs the other way (5 = most severe), so ESI = 6 - severity."""
        return 6 - self.severity

    def __post_init__(self):
        # Simple rule: more severe → usually shorter treatment time
        # You can tweak this later.
        if self.treatment_remaining == 0:
            # Example: severity 5 → 15 min, severity 1 → 35 min
            base = 35
            self.treatment_remaining = base - (self.severity * 4)


@dataclass
class Doctor:
    id: int
    name: str
    busy: bool = False
    current_patient_id: Optional[int] = None


@dataclass
class Bed:
    id: int
    occupied: bool = False
    current_patient_id: Optional[int] = None


@dataclass
class Event:
    timestamp: int  # simulated time in minutes
    event_type: str  # "ARRIVAL", "ASSIGNED", "DISCHARGED"
    patient_id: int
    details: str = ""
