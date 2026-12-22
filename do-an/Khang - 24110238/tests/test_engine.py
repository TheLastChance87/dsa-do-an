import sys
from pathlib import Path
import unittest

tv3_root = Path(__file__).resolve().parents[1]
project_dir = tv3_root.parent
sys.path[:0] = [
    str(tv3_root / "src"),
    str(project_dir / "Hau - 24110209" / "src"),
    str(project_dir / "Thinh - 24110338" / "src"),
    str(project_dir / "Lê Quang Duy - 24110181" / "src"),
]

from engine import Engine, EngineConsistencyError
from hash_table import HashTable
from heap import Heap
from patient import Patient
from recent import RecentBuffer


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.index = HashTable()
        self.heap = Heap()
        self.recent = RecentBuffer(capacity=2)
        self.engine = Engine(self.index, self.heap, self.recent)

    def assert_consistent(self):
        ids = [p.id for p in self.heap._data]
        self.assertEqual({p.id for p in self.index.values()}, set(ids))
        self.assertEqual(len(ids), len(set(ids)))
        for patient in self.heap._data:
            self.assertIs(self.index.get(patient.id), patient)

    def add(self, key, urgency, seq):
        self.assertTrue(self.engine.add(Patient(key, key, urgency, seq)))
        self.assert_consistent()

    def test_add_find(self):
        self.add('A', 2, 1)
        self.assertEqual(self.engine.find('A'), Patient('A', 'A', 2, 1))
        self.assertIsNone(self.engine.find('missing'))

    def test_id_surrounding_spaces(self):
        for key in (' A', 'A ', '\tA'):
            with self.assertRaises(ValueError):
                self.engine.add(Patient(key, 'An', 2, 1))
        self.assert_consistent()
        self.add('A', 2, 1)

    def test_duplicate(self):
        self.add('A', 2, 1)
        self.assertFalse(self.engine.add(Patient('A', 'other', 5, 2)))
        self.assertEqual(self.engine.find('A').urgency, 2)
        self.assert_consistent()

    def test_priority(self):
        self.add('A', 2, 1)
        self.add('B', 5, 2)
        self.assertEqual(self.engine.call_next().id, 'B')
        self.assertIsNone(self.engine.find('B'))
        self.assertEqual(self.engine.latest()[0].id, 'B')
        self.assert_consistent()

    def test_tie_break(self):
        self.add('B', 5, 2)
        self.add('A', 5, 1)
        self.assertEqual(self.engine.call_next().id, 'A')
        self.assert_consistent()
        self.assertEqual(self.engine.call_next().id, 'B')
        self.assert_consistent()

    def test_update_increase(self):
        self.add('A', 1, 1)
        self.add('B', 4, 2)
        self.assertEqual(self.engine.update_urgency('A', 5).urgency, 5)
        self.assertEqual(self.engine.find('A').urgency, 5)
        self.assert_consistent()
        self.assertEqual(self.engine.call_next().id, 'A')
        self.assert_consistent()

    def test_update_decrease(self):
        self.add('A', 5, 1)
        self.add('B', 4, 2)
        self.engine.update_urgency('A', 1)
        self.assertEqual(self.engine.find('A').urgency, 1)
        self.assert_consistent()
        self.assertEqual(self.engine.call_next().id, 'B')
        self.assert_consistent()

    def test_update_same_preserves_seq(self):
        self.add('A', 4, 1)
        self.assertEqual(self.engine.update_urgency('A', 4).seq, 1)
        self.assert_consistent()

    def test_leave_highest(self):
        self.add('A', 2, 1)
        self.add('B', 5, 2)
        self.assertEqual(self.engine.leave('B').id, 'B')
        self.assertIsNone(self.engine.find('B'))
        self.assertEqual(self.engine.latest(), [])
        self.assert_consistent()
        self.assertEqual(self.engine.call_next().id, 'A')
        self.assert_consistent()

    def test_leave_other(self):
        self.add('A', 5, 1)
        self.add('B', 2, 2)
        self.assertEqual(self.engine.leave('B').id, 'B')
        self.assert_consistent()
        self.assertEqual(self.engine.call_next().id, 'A')
        self.assert_consistent()

    def test_empty_missing(self):
        self.assertIsNone(self.engine.call_next())
        self.assertIsNone(self.engine.leave('X'))
        self.assertIsNone(self.engine.update_urgency('X', 3))
        self.assertEqual(self.engine.latest(), [])
        self.assert_consistent()

    def test_invalid_inputs(self):
        self.add('A', 3, 1)
        for value in (0, 6, True, '5', 2.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.engine.update_urgency('A', value)
        with self.assertRaises(ValueError):
            self.engine.add(Patient('B', 'B', 0, 2))
        with self.assertRaises(ValueError):
            self.engine.add(Patient('B', 'B', 2, 0))
        with self.assertRaises(ValueError):
            self.engine.add(Patient(' ', 'B', 2, 2))
        with self.assertRaises(ValueError):
            self.engine.latest(-1)
        self.assertEqual(self.engine.find('A').urgency, 3)
        self.assertIsNone(self.engine.find('B'))
        self.assert_consistent()

    def test_recent_capacity(self):
        for i in range(1, 4):
            self.add(str(i), 2, i)
            self.engine.call_next()
            self.assert_consistent()
        self.assertEqual([p.id for p in self.engine.latest()], ['3', '2'])
        self.assertEqual(self.engine.latest(0), [])
        self.assertEqual([p.id for p in self.engine.latest(1)], ['3'])

    def test_snapshots(self):
        patient = Patient('A', 'An', 3, 1)
        self.assertTrue(self.engine.add(patient))
        patient.urgency = 5
        self.engine.find('A').urgency = 1
        self.engine.waiting_records()[0].urgency = 4
        self.assertEqual(self.engine.find('A').urgency, 3)
        self.assert_consistent()
        called = self.engine.call_next()
        called.urgency = 5
        self.engine.latest()[0].urgency = 1
        self.assertEqual(self.engine.latest()[0].urgency, 3)
        self.assert_consistent()

    def test_detect_missing_heap_record(self):
        self.add('A', 3, 1)
        # Inject a faulty state on purpose; this tests a local consistency guard.
        self.heap.remove('A')
        with self.assertRaises(EngineConsistencyError):
            self.engine.leave('A')
        with self.assertRaises(EngineConsistencyError):
            self.engine.find('A')

    def test_partial_write_failure_blocks_all_operations(self):
        def broken_push(patient):
            raise RuntimeError("injected failure")
        self.heap.push = broken_push
        with self.assertRaises(RuntimeError):
            self.engine.add(Patient('A', 'An', 3, 1))
        self.assertIn('A', self.index)
        for action in (lambda: self.engine.find('A'), self.engine.call_next,
                       lambda: self.engine.leave('A'), lambda: self.engine.update_urgency('A', 4),
                       lambda: self.engine.add(Patient('B', 'B', 2, 2)),
                       self.engine.latest, self.engine.waiting_records):
            with self.assertRaises(EngineConsistencyError):
                action()

    def test_mixed_sequence(self):
        for key, u, seq in [('A', 2, 1), ('B', 5, 2), ('C', 3, 3), ('D', 5, 4)]:
            self.add(key, u, seq)
        self.engine.update_urgency('A', 5)
        self.assert_consistent()
        self.engine.leave('B')
        self.assert_consistent()
        for key in ('A', 'D', 'C'):
            self.assertEqual(self.engine.call_next().id, key)
            self.assert_consistent()
        self.assertIsNone(self.engine.call_next())
        self.assertEqual([p.id for p in self.engine.latest()], ['C', 'D'])


if __name__ == '__main__':
    unittest.main()
