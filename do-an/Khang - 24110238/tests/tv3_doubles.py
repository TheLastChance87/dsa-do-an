"""Simple reference test doubles; NOT TV1/TV2/TV4 implementations or benchmarks."""
from patient import Patient


class FakeHash:
    def __init__(self):
        self.records: dict[str, Patient] = {}

    def put(self, key, patient):
        self.records[key] = patient

    def get(self, key):
        return self.records.get(key)

    def remove(self, key):
        return self.records.pop(key, None)

    def values(self):
        return self.records.values()


class FakeHeap:
    def __init__(self):
        self.records: list[Patient] = []

    def push(self, patient):
        self.records.append(patient)

    def pop(self):
        if not self.records:
            return None
        patient = min(self.records, key=lambda p: (-p.urgency, p.seq))
        self.records.remove(patient)
        return patient

    def remove(self, key):
        for i, patient in enumerate(self.records):
            if patient.id == key:
                return self.records.pop(i)
        return None

    def update_urgency(self, key, urgency):
        for patient in self.records:
            if patient.id == key:
                patient.urgency = urgency
                return patient
        return None


class FakeRecent:
    def __init__(self, capacity=10):
        self.capacity = capacity
        self.records = []

    def push(self, patient):
        self.records.insert(0, patient)
        del self.records[self.capacity:]

    def latest(self, n):
        return self.records[:n]
