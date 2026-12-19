"""TV3 draft: dependency-injected clinic engine; no real DSA implementation here."""
from dataclasses import replace
from contextlib import contextmanager
from typing import Iterable, Optional, Protocol

from patient import Patient


class HashPort(Protocol):
    def put(self, key: str, patient: Patient) -> None: ...
    def get(self, key: str) -> Optional[Patient]: ...
    def remove(self, key: str) -> Optional[Patient]: ...
    def values(self) -> Iterable[Patient]: ...


class HeapPort(Protocol):
    def push(self, patient: Patient) -> None: ...
    def pop(self) -> Optional[Patient]: ...
    def remove(self, key: str) -> Optional[Patient]: ...
    def update_urgency(self, key: str, urgency: int) -> Optional[Patient]: ...


class RecentPort(Protocol):
    def push(self, patient: Patient) -> None: ...
    def latest(self, n: int) -> Iterable[Patient]: ...


class EngineConsistencyError(RuntimeError):
    """The injected components violated the shared interface contract."""


class Engine:
    def __init__(self, index: HashPort, heap: HeapPort, recent: RecentPort):
        # All three components must initially be empty; load using add().
        self._index = index
        self._heap = heap
        self._recent = recent
        self._healthy = True

    def _ensure_healthy(self):
        if not self._healthy:
            raise EngineConsistencyError("engine is unsafe; rebuild from a verified snapshot")

    @contextmanager
    def _mutation(self):
        try:
            yield
        except Exception:
            self._healthy = False
            raise

    @staticmethod
    def _validate_urgency(urgency: int) -> None:
        # Confirmed range: 1 to 5.
        if type(urgency) is not int or not 1 <= urgency <= 5:
            raise ValueError("urgency must be an integer from 1 to 5")

    @staticmethod
    def _validate_id(key: str) -> None:
        if not isinstance(key, str) or not key.strip():
            raise ValueError("id must be a non-empty string")

    @classmethod
    def _validate_patient(cls, patient: Patient) -> None:
        cls._validate_id(patient.id)
        if not isinstance(patient.name, str) or not patient.name.strip():
            raise ValueError("name must be a non-empty string")
        cls._validate_urgency(patient.urgency)
        if type(patient.seq) is not int or patient.seq < 1:
            raise ValueError("seq must be a positive integer")

    def add(self, patient: Patient) -> bool:
        """Register a new waiting patient. Duplicate id -> False."""
        self._ensure_healthy()
        self._validate_patient(patient)
        if self._index.get(patient.id) is not None:
            return False
        # Isolate input from external mutation; both structures share this copy.
        record = replace(patient)
        with self._mutation():
            self._index.put(record.id, record)
            self._heap.push(record)
            return True

    def find(self, key: str) -> Optional[Patient]:
        self._ensure_healthy()
        self._validate_id(key)
        patient = self._index.get(key)
        return None if patient is None else replace(patient)

    def call_next(self) -> Optional[Patient]:
        self._ensure_healthy()
        with self._mutation():
            patient = self._heap.pop()
            if patient is None:
                return None
            removed = self._index.remove(patient.id)
            if removed is not patient:
                raise EngineConsistencyError("pop and hash removal disagree")
            self._recent.push(replace(patient))
            return replace(patient)

    def update_urgency(self, key: str, urgency: int) -> Optional[Patient]:
        self._ensure_healthy()
        self._validate_id(key)
        self._validate_urgency(urgency)
        patient = self._index.get(key)
        if patient is None:
            return None
        # Heap must compare old and new priority and mutate the shared record.
        # Do not change patient.urgency before invoking heap.update_urgency().
        with self._mutation():
            updated = self._heap.update_urgency(key, urgency)
            if updated is not patient or patient.urgency != urgency:
                raise EngineConsistencyError("heap update violated shared-record contract")
            return replace(patient)

    def leave(self, key: str) -> Optional[Patient]:
        """TC2: cancel a waiting patient's visit without adding to recent."""
        self._ensure_healthy()
        self._validate_id(key)
        patient = self._index.get(key)
        if patient is None:
            return None
        with self._mutation():
            removed = self._heap.remove(key)
            if removed is not patient:
                raise EngineConsistencyError("heap removal disagrees with hash lookup")
            if self._index.remove(key) is not patient:
                raise EngineConsistencyError("hash removal disagrees with heap removal")
            return replace(patient)

    def latest(self, n: int = 10) -> list[Patient]:
        self._ensure_healthy()
        if type(n) is not int or n < 0:
            raise ValueError("n must be a non-negative integer")
        return [replace(p) for p in self._recent.latest(n)]

    def waiting_records(self) -> list[Patient]:
        """Snapshot for saving CSV, not for answering MC1/MC2."""
        self._ensure_healthy()
        return [replace(p) for p in self._index.values()]
