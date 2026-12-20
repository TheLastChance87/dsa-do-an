"""Kiểm thử tích hợp toàn hệ thống: TV1 (HashTable) + TV2 (Heap) + TV3 (Engine) + TV4 (CLI/Storage/Recent)."""

import random
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
REPO_DO_AN = ROOT.parent

TV1_SRC = REPO_DO_AN / "Hau - 24110209" / "src"
TV2_SRC = ROOT / "src"
TV3_SRC = REPO_DO_AN / "Khang - 24110238" / "src"
TV4_ROOT = REPO_DO_AN / "Lê Quang Duy - 24110181"
TV4_SRC = TV4_ROOT / "src"

for path in (TV4_SRC, TV3_SRC, TV2_SRC, TV1_SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import cli  # noqa: E402
import storage  # noqa: E402
from engine import Engine  # noqa: E402
from hash_table import HashTable  # noqa: E402
from heap import Heap  # noqa: E402
from patient import Patient  # noqa: E402
from recent import RecentBuffer  # noqa: E402


class TestFullIntegrationTV2(unittest.TestCase):
    def test_random_engine_sequence_with_real_components(self):
        for seed in (1, 42, 2026):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                index = HashTable()
                heap = Heap()
                recent = RecentBuffer(10)
                engine = Engine(index, heap, recent)
                waiting, history = {}, []
                seq = 0

                for step in range(1000):
                    op = rng.choice(("add", "find", "update", "leave", "call", "latest"))
                    key = f"BN{rng.randrange(60):03d}"
                    urgency = rng.randint(1, 5)
                    if op == "add":
                        seq += 1
                        patient = Patient(key, key, urgency, seq)
                        expected = key not in waiting
                        self.assertEqual(engine.add(patient), expected)
                        if expected:
                            waiting[key] = Patient(key, key, urgency, seq)
                    elif op == "find":
                        self.assertEqual(engine.find(key), waiting.get(key))
                    elif op == "update":
                        if key in waiting:
                            waiting[key].urgency = urgency
                        self.assertEqual(engine.update_urgency(key, urgency), waiting.get(key))
                    elif op == "leave":
                        self.assertEqual(engine.leave(key), waiting.pop(key, None))
                    elif op == "call":
                        expected = min(
                            waiting.values(),
                            key=lambda p: (-p.urgency, p.seq),
                            default=None,
                        )
                        self.assertEqual(engine.call_next(), expected)
                        if expected is not None:
                            waiting.pop(expected.id)
                            history = [expected, *history][:10]
                    else:
                        n = rng.randrange(15)
                        self.assertEqual(engine.latest(n), history[:n])

                    heap.check_invariants()
                    self.assertEqual(len(heap), len(index))
                    self.assertEqual(len(heap), len(waiting))
                    for p in index.values():
                        self.assertIn(p.id, heap)

    def _run_csv_check(self, csv_name: str, expected_rows: int):
        csv_path = TV4_ROOT / "data" / csv_name
        rows = storage.load(csv_path)
        by_id = {row["id"]: dict(row) for row in rows}
        self.assertEqual(len(rows), expected_rows)

        index = HashTable()
        heap = Heap()
        recent = RecentBuffer(10)
        engine = Engine(index, heap, recent)

        self.assertEqual(cli.nap_du_lieu(engine, csv_path), expected_rows)
        heap.check_invariants()

        first = rows[0]
        self.assertEqual(engine.find(first["id"]), Patient(**first))
        self.assertIsNone(engine.find("TV2-NOT-FOUND"))
        self.assertFalse(engine.add(Patient(**first)))

        new_row = {
            "id": "TV2-CHECK",
            "name": "Integration check",
            "urgency": 1,
            "seq": expected_rows + 1,
        }
        self.assertTrue(engine.add(Patient(**new_row)))
        new_row["urgency"] = 5
        self.assertEqual(engine.update_urgency(new_row["id"], 5), Patient(**new_row))
        self.assertEqual(engine.find(new_row["id"]), Patient(**new_row))
        by_id[new_row["id"]] = new_row

        leaving = by_id.pop(rows[-1]["id"])
        self.assertEqual(engine.leave(leaving["id"]), Patient(**leaving))
        self.assertIsNone(engine.find(leaving["id"]))
        self.assertEqual(engine.latest(), [])

        expected_calls = sorted(
            by_id.values(), key=lambda row: (-row["urgency"], row["seq"])
        )[:12]
        for expected in expected_calls:
            self.assertEqual(engine.call_next(), Patient(**expected))
            self.assertIsNone(engine.find(expected["id"]))
            del by_id[expected["id"]]

        self.assertEqual(
            engine.latest(20),
            [Patient(**row) for row in reversed(expected_calls[-10:])],
        )
        heap.check_invariants()

        snapshots = [cli.sang_dict(p) for p in engine.waiting_records()]
        self.assertEqual(len(snapshots), expected_rows - 12)
        self.assertEqual({row["id"]: row for row in snapshots}, by_id)

        with TemporaryDirectory() as workdir:
            output = Path(workdir) / "waiting.csv"
            storage.save(output, snapshots)
            reloaded = storage.load(output)
            self.assertEqual(reloaded, snapshots)

    def test_csv_10k_with_real_heap(self):
        self._run_csv_check("patients_10k.csv", 10_000)

    def test_csv_100k_with_real_heap(self):
        self._run_csv_check("patients_100k.csv", 100_000)


if __name__ == "__main__":
    unittest.main()
