"""Proposed shared model. Confirm with the team before integration."""
from dataclasses import dataclass


@dataclass
class Patient:
    id: str
    name: str
    urgency: int
    seq: int
