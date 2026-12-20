"""Nối Engine thật của TV3 vào test/benchmark.

Giao diện chung mà test và benchmark dùng:
    add(pid, name, urgency, seq) / find(pid) / call_next() /
    update_priority(pid, urgency) -> bool / remove(pid) -> bool
Engine thật có tên method khác (add(Patient), update_urgency, leave) nên cần lớp EngineAdapter bên dưới.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))       # để import bench.naive
from bench.naive import NaiveQueue

DOAN = HERE.parents[2]                         # .../do-an

# ==== CHỈ SỬA PHẦN NÀY (xem hướng dẫn) =====================================
KHANG = DOAN / "Khang - 24110238"
HAU = DOAN / "Hau - 24110209"
DUY = DOAN / "Lê Quang Duy - 24110181"

# Thư mục chứa module cần import
SRC_DIRS = [KHANG / "src", HAU / "src", DUY / "src", KHANG / "tests", DOAN / "Thinh - 24110338" / "src"]

# "fake": dùng FakeHeap của Khang (O(n), CHỈ để chạy test, KHÔNG dùng để đo benchmark)
# "real": dùng Heap thật của Thịnh sau khi vào main (điền 2 dòng import bên dưới)
HEAP_MODE = "real"


def build_parts():
    """Trả về (Engine, Patient, index, heap, recent)."""
    for d in SRC_DIRS:
        sys.path.insert(0, str(d))
    from engine import Engine
    from patient import Patient
    from hash_table import HashTable           # Hậu
    from recent import RecentBuffer            # Duy
    if HEAP_MODE == "real":
        from heap import Heap          # TODO: đổi theo file/class của Thịnh
        heap = Heap()
    else:
        from tv3_doubles import FakeHeap       # Khang
        heap = FakeHeap()
    return Engine, Patient, HashTable(), heap, RecentBuffer()   # nếu constructor cần tham số thì điền vào
# ===========================================================================


class EngineAdapter:
    def __init__(self, engine, patient_cls):
        self.e = engine
        self.P = patient_cls

    def add(self, pid, name, urgency, seq):
        return self.e.add(self.P(id=pid, name=name, urgency=urgency, seq=seq))

    def find(self, pid):
        return self.e.find(pid)

    def call_next(self):
        return self.e.call_next()

    def update_priority(self, pid, urgency):
        return self.e.update_urgency(pid, urgency) is not None

    def remove(self, pid):
        return self.e.leave(pid) is not None


def make_naive():
    return NaiveQueue()


def make_engine():
    Engine, Patient, index, heap, recent = build_parts()
    return EngineAdapter(Engine(index, heap, recent), Patient)


IMPLS = {"naive_list": make_naive}
# Bỏ dấu # ở dòng dưới để test với Engine thật (dùng FakeHeap khi HEAP_MODE = "fake"):
IMPLS["engine_heap_hash"] = make_engine
