"""Unit tests cho Binary Max-Heap tự cài (TV2)."""

import random
import sys
import unittest
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_DO_AN = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(REPO_DO_AN / "Khang - 24110238" / "src"))

from heap import Heap  # noqa: E402
from patient import Patient  # noqa: E402


class TestHeap(unittest.TestCase):
    def test_empty_heap(self):
        h = Heap()
        self.assertEqual(len(h), 0)
        self.assertIsNone(h.peek())
        self.assertIsNone(h.pop())
        self.assertIsNone(h.remove("BN000001"))
        self.assertIsNone(h.update_urgency("BN000001", 3))
        self.assertFalse("BN000001" in h)
        h.check_invariants()

    def test_single_element_index_zero(self):
        h = Heap()
        p = Patient("BN000001", "An", 3, 1)
        h.push(p)
        self.assertEqual(len(h), 1)
        self.assertIn("BN000001", h)
        self.assertIs(h.peek(), p)
        h.check_invariants()

        # Cập nhật phần tử ở đúng index 0
        updated = h.update_urgency("BN000001", 5)
        self.assertIs(updated, p)
        self.assertEqual(p.urgency, 5)
        self.assertEqual(p.seq, 1)
        h.check_invariants()

        # Xóa phần tử ở đúng index 0
        removed = h.remove("BN000001")
        self.assertIs(removed, p)
        self.assertEqual(len(h), 0)
        self.assertNotIn("BN000001", h)
        h.check_invariants()

    def test_priority_and_tie_break(self):
        h = Heap()
        patients = [
            Patient("BN1", "A", 2, 1),
            Patient("BN2", "B", 5, 4),
            Patient("BN3", "C", 5, 2),
            Patient("BN4", "D", 3, 3),
            Patient("BN5", "E", 5, 5),
            Patient("BN6", "F", 2, 0),
        ]
        for p in patients:
            h.push(p)
            h.check_invariants()

        order = []
        while len(h) > 0:
            order.append(h.pop().id)
            h.check_invariants()

        self.assertEqual(order, ["BN3", "BN2", "BN5", "BN4", "BN6", "BN1"])
        self.assertIsNone(h.pop())

    def test_duplicate_id_rejected(self):
        h = Heap()
        p1 = Patient("BN1", "A", 3, 1)
        h.push(p1)
        with self.assertRaises(ValueError):
            h.push(Patient("BN1", "Dup", 5, 2))
        self.assertEqual(len(h), 1)
        self.assertIs(h.peek(), p1)
        h.check_invariants()

    def test_update_urgency_increase_decrease_same(self):
        h = Heap()
        p1 = Patient("BN1", "A", 1, 1)
        p2 = Patient("BN2", "B", 3, 2)
        p3 = Patient("BN3", "C", 5, 3)
        for p in (p1, p2, p3):
            h.push(p)

        # Tăng p1 lên 5 -> vì seq=1 < seq=3 nên p1 phải lên đầu
        res = h.update_urgency("BN1", 5)
        self.assertIs(res, p1)
        self.assertEqual((p1.urgency, p1.seq), (5, 1))
        self.assertIs(h.peek(), p1)
        h.check_invariants()

        # Giữ nguyên mức -> không đổi seq, giữ đúng bất biến
        res = h.update_urgency("BN1", 5)
        self.assertIs(res, p1)
        self.assertEqual(p1.seq, 1)
        h.check_invariants()

        # Giảm p1 xuống 2 -> p3 (5,3) lên đầu, rồi p2 (3,2), rồi p1 (2,1)
        res = h.update_urgency("BN1", 2)
        self.assertIs(res, p1)
        self.assertEqual((p1.urgency, p1.seq), (2, 1))
        h.check_invariants()

        self.assertEqual([h.pop().id for _ in range(3)], ["BN3", "BN2", "BN1"])

    def test_update_urgency_invalid_input(self):
        h = Heap()
        p = Patient("BN1", "A", 3, 1)
        h.push(p)
        for bad in (0, 6, -1, True, False, "3", 3.0, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    h.update_urgency("BN1", bad)
        self.assertEqual(p.urgency, 3)
        h.check_invariants()

    def test_remove_root_last_and_middle_sift_up(self):
        # Dựng heap sao cho khi xóa node giữa bên nhánh trái, phần tử cuối (nhánh phải)
        # có ưu tiên cao hơn cha của node bị xóa -> bắt buộc sift_up.
        # Cây:
        #           0: (5,1)
        #        /            \
        #     1: (2,2)       2: (4,3)
        #    /      \       /      \
        # 3:(1,4) 4:(1,5) 5:(3,6) 6:(4,7)
        # Xóa index 3 (1,4): phần tử cuối index 6 (4,7) nhảy vào index 3,
        # lớn hơn cha index 1 (2,2) -> phải sift_up lên index 1!
        h = Heap()
        nodes = [
            Patient("N0", "0", 5, 1),
            Patient("N1", "1", 2, 2),
            Patient("N2", "2", 4, 3),
            Patient("N3", "3", 1, 4),
            Patient("N4", "4", 1, 5),
            Patient("N5", "5", 3, 6),
            Patient("N6", "6", 4, 7),
        ]
        for p in nodes:
            h.push(p)
        h.check_invariants()

        # Xóa node kích hoạt sift_up
        removed = h.remove("N3")
        self.assertIs(removed, nodes[3])
        self.assertNotIn("N3", h)
        h.check_invariants()

        # Xóa root
        removed_root = h.remove("N0")
        self.assertIs(removed_root, nodes[0])
        h.check_invariants()

        # Xóa phần tử cuối hiện tại
        last_id = h._data[-1].id
        self.assertEqual(h.remove(last_id).id, last_id)
        h.check_invariants()

        # Xóa lại id đã xóa -> None
        self.assertIsNone(h.remove("N3"))
        h.check_invariants()

    def test_randomized_differential_against_reference(self):
        for seed in (7, 42, 2026):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                h = Heap()
                ref = {}
                seq = 0
                for step in range(1500):
                    op = rng.choice(("push", "pop", "remove", "update", "peek"))
                    key = f"BN{rng.randrange(120):04d}"
                    urgency = rng.randint(1, 5)
                    if op == "push":
                        if key not in ref:
                            seq += 1
                            p = Patient(key, key, urgency, seq)
                            h.push(p)
                            ref[key] = p
                    elif op == "pop":
                        expected = min(
                            ref.values(),
                            key=lambda p: (-p.urgency, p.seq),
                            default=None,
                        )
                        got = h.pop()
                        self.assertIs(got, expected)
                        if expected is not None:
                            del ref[expected.id]
                    elif op == "remove":
                        expected = ref.pop(key, None)
                        got = h.remove(key)
                        self.assertIs(got, expected)
                    elif op == "update":
                        expected = ref.get(key)
                        got = h.update_urgency(key, urgency)
                        self.assertIs(got, expected)
                        if expected is not None:
                            self.assertEqual(expected.urgency, urgency)
                    else:
                        expected = min(
                            ref.values(),
                            key=lambda p: (-p.urgency, p.seq),
                            default=None,
                        )
                        self.assertIs(h.peek(), expected)

                    self.assertEqual(len(h), len(ref))
                    h.check_invariants()


if __name__ == "__main__":
    unittest.main()
