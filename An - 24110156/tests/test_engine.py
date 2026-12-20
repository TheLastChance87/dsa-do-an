"""Test tự động cho Engine. Chạy: pytest -q
Mỗi test chạy trên TẤT CẢ cài đặt trong IMPLS (naive làm chuẩn đối chiếu, Engine thật sau khi nối adapter).
"""
import os, random, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bench.adapters import IMPLS


@pytest.fixture(params=list(IMPLS))
def q(request):
    return IMPLS[request.param]()


def order(q):
    out = []
    while (p := q.call_next()) is not None:
        out.append(p.id)
    return out


# ---- Thêm / gọi ca ----
def test_empty_queue_returns_none(q):
    assert q.call_next() is None

def test_call_highest_urgency_first(q):
    q.add("a", "A", 2, 1); q.add("b", "B", 5, 2); q.add("c", "C", 3, 3)
    assert order(q) == ["b", "c", "a"]

def test_same_urgency_fifo_by_seq(q):
    for i, pid in enumerate("abcd"):
        q.add(pid, pid.upper(), 4, i + 1)
    assert order(q) == list("abcd")

def test_same_urgency_respects_seq_not_insert_order(q):
    q.add("late", "L", 3, 11); q.add("early", "E", 3, 2)
    assert order(q)[0] == "early"

def test_single_patient(q):
    q.add("x", "X", 1, 1)
    assert q.call_next().id == "x" and q.call_next() is None

def test_boundary_urgency_1_and_5(q):
    q.add("lo", "L", 1, 1); q.add("hi", "H", 5, 2)
    assert order(q) == ["hi", "lo"]

def test_invalid_urgency_rejected(q):
    for bad in (0, 6, -1):
        with pytest.raises(ValueError):
            q.add("z", "Z", bad, 1)


# ---- Tìm ----
def test_find_existing(q):
    q.add("a", "Alice", 3, 1)
    assert q.find("a").name == "Alice"

def test_find_missing_returns_none(q):
    assert q.find("nope") is None

def test_find_after_called_is_none(q):
    q.add("a", "A", 3, 1); q.call_next()
    assert q.find("a") is None


# ---- Đổi mức khẩn (TC1) ----
def test_update_raises_priority(q):
    q.add("a", "A", 1, 1); q.add("b", "B", 3, 2)
    assert q.update_priority("a", 5) is True
    assert q.call_next().id == "a"

def test_update_lowers_priority(q):
    q.add("a", "A", 5, 1); q.add("b", "B", 3, 2)
    q.update_priority("a", 1)
    assert q.call_next().id == "b"

def test_update_same_urgency_keeps_order(q):
    q.add("a", "A", 3, 1); q.add("b", "B", 3, 2)
    q.update_priority("b", 3)
    assert order(q) == ["a", "b"]

def test_update_missing_id(q):
    assert not q.update_priority("ghost", 4)

def test_update_invalid_value(q):
    q.add("a", "A", 3, 1)
    with pytest.raises(ValueError):
        q.update_priority("a", 9)


# ---- Rời hàng đợi ----
def test_remove_existing(q):
    q.add("a", "A", 3, 1); q.add("b", "B", 2, 2)
    assert q.remove("a") is True
    assert q.find("a") is None and order(q) == ["b"]

def test_remove_missing_id(q):
    assert not q.remove("ghost")

def test_remove_top_priority_then_call(q):
    q.add("a", "A", 5, 1); q.add("b", "B", 4, 2)
    q.remove("a")
    assert q.call_next().id == "b"

def test_remove_twice(q):
    q.add("a", "A", 3, 1)
    assert q.remove("a") and not q.remove("a")


# ---- Ngẫu nhiên đối chiếu với mô hình đúng (sort) ----
def test_random_matches_reference_sort(q):
    rng = random.Random(42)
    rows = [(f"p{i}", f"N{i}", rng.randint(1, 5), i + 1) for i in range(500)]
    for r in rows:
        q.add(*r)
    expected = [r[0] for r in sorted(rows, key=lambda r: (-r[2], r[3]))]
    assert order(q) == expected

def test_random_mixed_operations(q):
    rng = random.Random(7)
    model = {}
    for i in range(300):
        q.add(f"p{i}", "n", u := rng.randint(1, 5), i + 1); model[f"p{i}"] = [u, i + 1]
    for _ in range(200):
        pid = f"p{rng.randrange(300)}"
        if pid not in model:
            continue
        if rng.random() < .5:
            u = rng.randint(1, 5); q.update_priority(pid, u); model[pid][0] = u
        else:
            q.remove(pid); del model[pid]
    expected = [k for k, _ in sorted(model.items(), key=lambda kv: (-kv[1][0], kv[1][1]))]
    assert order(q) == expected
