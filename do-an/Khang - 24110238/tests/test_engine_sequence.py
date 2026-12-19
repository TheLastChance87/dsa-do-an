"""Reference-model test with deterministic random operations on test doubles."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import random
import unittest

from engine import Engine
from patient import Patient
from tv3_doubles import FakeHash, FakeHeap, FakeRecent


class TestEngineSequence(unittest.TestCase):
    def test_random_operations_match_reference(self):
        for seed in (1, 42, 2026):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                index, heap, recent = FakeHash(), FakeHeap(), FakeRecent(10)
                engine = Engine(index, heap, recent)
                waiting, history = {}, []
                seq = 0
                for step in range(1000):
                    op = rng.choice(('add', 'find', 'update', 'leave', 'call', 'latest'))
                    key = f'BN{rng.randrange(60):03d}'
                    urgency = rng.randint(1, 5)
                    with self.subTest(step=step, op=op):
                        if op == 'add':
                            seq += 1
                            patient = Patient(key, key, urgency, seq)
                            expected = key not in waiting
                            self.assertEqual(engine.add(patient), expected)
                            if expected:
                                waiting[key] = Patient(key, key, urgency, seq)
                        elif op == 'find':
                            self.assertEqual(engine.find(key), waiting.get(key))
                        elif op == 'update':
                            if key in waiting:
                                waiting[key].urgency = urgency
                            self.assertEqual(engine.update_urgency(key, urgency), waiting.get(key))
                        elif op == 'leave':
                            self.assertEqual(engine.leave(key), waiting.pop(key, None))
                        elif op == 'call':
                            expected = min(waiting.values(), key=lambda p: (-p.urgency, p.seq), default=None)
                            self.assertEqual(engine.call_next(), expected)
                            if expected is not None:
                                waiting.pop(expected.id)
                                history = [expected, *history][:10]
                        else:
                            n = rng.randrange(15)
                            self.assertEqual(engine.latest(n), history[:n])
                        self.assertEqual({p.id: p for p in engine.waiting_records()}, waiting)
                        self.assertEqual({p.id: p for p in heap.records}, waiting)
                        self.assertEqual(len(heap.records), len(waiting))
                        self.assertEqual(engine.latest(), history)
                        for p in heap.records:
                            self.assertIs(index.get(p.id), p)
