"""Đo thời gian các thao tác MC2/TC1/TC2 (Heap tự cài so với mảng không sắp xếp và mảng sắp xếp).

Chạy từ thư mục Thinh - 24110338:
    python bench/bench_heap.py
"""

import bisect
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_DO_AN = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(REPO_DO_AN / "Hau - 24110209" / "src"))
sys.path.insert(0, str(REPO_DO_AN / "Khang - 24110238" / "src"))

from heap import Heap  # noqa: E402
from patient import Patient  # noqa: E402

SIZES = [10_000, 100_000]
REPEATS = 5


def make_patients(n: int, rng: random.Random) -> list[Patient]:
    return [
        Patient(f"BN{i:06d}", f"Benh nhan {i}", rng.randint(1, 5), i)
        for i in range(1, n + 1)
    ]


def bench_heap_ops(n: int, rng: random.Random, op_count: int = 1_000):
    """Trả về thời gian trung bình (µs/thao tác) cho pop+push (ca mới ngẫu nhiên),
    update_urgency và remove+push."""
    base = make_patients(n, rng)
    h = Heap()
    for p in base:
        h.push(Patient(p.id, p.name, p.urgency, p.seq))

    # 1. call_next (pop) + push bệnh nhân mới (urgency ngẫu nhiên 1..5, seq tăng)
    new_urg = [rng.randint(1, 5) for _ in range(op_count)]
    next_seq = n + 1
    t0 = time.perf_counter()
    for i, u in enumerate(new_urg):
        h.pop()
        h.push(Patient(f"NEW{i:06d}", "Moi", u, next_seq + i))
    t_pop_push = (time.perf_counter() - t0) / op_count * 1e6

    # 2. update_urgency (TC1) trên các mã đang có trong heap
    active_ids = [p.id for p in h._data]
    sample_ids = [rng.choice(active_ids) for _ in range(op_count)]
    upd_urg = [rng.randint(1, 5) for _ in range(op_count)]
    t0 = time.perf_counter()
    for pid, u in zip(sample_ids, upd_urg):
        h.update_urgency(pid, u)
    t_update = (time.perf_counter() - t0) / op_count * 1e6

    # 3. remove (TC2) + push lại để giữ kích thước n
    t0 = time.perf_counter()
    for pid in sample_ids:
        removed = h.remove(pid)
        h.push(removed)
    t_remove_push = (time.perf_counter() - t0) / op_count * 1e6

    return t_pop_push, t_update, t_remove_push


def bench_naive_ops(n: int, rng: random.Random, op_count: int = 30):
    """Baseline mảng không sắp xếp (list quét tuyến tính)."""
    base = make_patients(n, rng)
    arr = [Patient(p.id, p.name, p.urgency, p.seq) for p in base]

    # 1. call_next (quét tìm cực trị + pop) + append bệnh nhân mới
    new_urg = [rng.randint(1, 5) for _ in range(op_count)]
    next_seq = n + 1
    t0 = time.perf_counter()
    for i, u in enumerate(new_urg):
        best_i = 0
        best_p = arr[0]
        for j in range(1, len(arr)):
            p = arr[j]
            if p.urgency > best_p.urgency or (
                p.urgency == best_p.urgency and p.seq < best_p.seq
            ):
                best_i = j
                best_p = p
        arr.pop(best_i)
        arr.append(Patient(f"NEW{i:06d}", "Moi", u, next_seq + i))
    t_pop_push = (time.perf_counter() - t0) / op_count * 1e6

    # 2. update_urgency (quét tìm theo id)
    sample_ids = [rng.choice(arr).id for _ in range(op_count)]
    upd_urg = [rng.randint(1, 5) for _ in range(op_count)]
    t0 = time.perf_counter()
    for pid, u in zip(sample_ids, upd_urg):
        for p in arr:
            if p.id == pid:
                p.urgency = u
                break
    t_update = (time.perf_counter() - t0) / op_count * 1e6

    # 3. remove (quét theo id + pop) + append
    t0 = time.perf_counter()
    for pid in sample_ids:
        for i, p in enumerate(arr):
            if p.id == pid:
                removed = arr.pop(i)
                arr.append(removed)
                break
    t_remove_push = (time.perf_counter() - t0) / op_count * 1e6

    return t_pop_push, t_update, t_remove_push


def bench_sorted_ops(n: int, rng: random.Random, op_count: int = 30):
    """Mảng sắp xếp tăng dần theo (urgency, -seq) để pop cuối O(1), chèn dùng bisect."""
    base = make_patients(n, rng)
    items = sorted(
        [(p.urgency, -p.seq, Patient(p.id, p.name, p.urgency, p.seq)) for p in base],
        key=lambda x: (x[0], x[1]),
    )
    keys = [(x[0], x[1]) for x in items]

    # 1. pop cuối O(1) + chèn bệnh nhân mới (urgency ngẫu nhiên 1..5 -> phải dịch phần tử O(n))
    new_urg = [rng.randint(1, 5) for _ in range(op_count)]
    next_seq = n + 1
    t0 = time.perf_counter()
    for i, u in enumerate(new_urg):
        keys.pop()
        items.pop()
        p = Patient(f"NEW{i:06d}", "Moi", u, next_seq + i)
        nk = (p.urgency, -p.seq)
        pos = bisect.bisect_left(keys, nk)
        keys.insert(pos, nk)
        items.insert(pos, (nk[0], nk[1], p))
    t_pop_push = (time.perf_counter() - t0) / op_count * 1e6

    # 2. update_urgency (quét theo id + xóa + chèn lại)
    sample_ids = [rng.choice(items)[2].id for _ in range(op_count)]
    upd_urg = [rng.randint(1, 5) for _ in range(op_count)]
    t0 = time.perf_counter()
    for pid, u in zip(sample_ids, upd_urg):
        for i, (_, _, p) in enumerate(items):
            if p.id == pid:
                items.pop(i)
                keys.pop(i)
                p.urgency = u
                nk = (p.urgency, -p.seq)
                pos = bisect.bisect_left(keys, nk)
                keys.insert(pos, nk)
                items.insert(pos, (nk[0], nk[1], p))
                break
    t_update = (time.perf_counter() - t0) / op_count * 1e6

    # 3. remove theo id + chèn lại
    t0 = time.perf_counter()
    for pid in sample_ids:
        for i, (u, nseq, p) in enumerate(items):
            if p.id == pid:
                items.pop(i)
                keys.pop(i)
                k = (u, nseq)
                pos = bisect.bisect_left(keys, k)
                keys.insert(pos, k)
                items.insert(pos, (u, nseq, p))
                break
    t_remove_push = (time.perf_counter() - t0) / op_count * 1e6

    return t_pop_push, t_update, t_remove_push


def median_runs(fn, n: int, seed_base: int):
    runs = [fn(n, random.Random(seed_base + r)) for r in range(REPEATS)]
    cols = len(runs[0])
    return tuple(statistics.median(run[c] for run in runs) for c in range(cols))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print(f"Python {sys.version.split()[0]}, trung vị {REPEATS} lần chạy (µs/thao tác)\n")
    print("| n | Thao tác | Heap + pos_map (µs) | Mảng không sắp xếp (µs) | Mảng sắp xếp (µs) |")
    print("|---:|---|---:|---:|---:|")

    for n in SIZES:
        h_pop, h_upd, h_rem = median_runs(bench_heap_ops, n, 1000 + n)
        n_pop, n_upd, n_rem = median_runs(bench_naive_ops, n, 2000 + n)
        s_pop, s_upd, s_rem = median_runs(bench_sorted_ops, n, 3000 + n)

        print(f"| {n:,} | pop + push (MC2) | {h_pop:.2f} | {n_pop:.1f} | {s_pop:.1f} |")
        print(f"| {n:,} | update_urgency (TC1) | {h_upd:.2f} | {n_upd:.1f} | {s_upd:.1f} |")
        print(f"| {n:,} | remove + push (TC2) | {h_rem:.2f} | {n_rem:.1f} | {s_rem:.1f} |")


if __name__ == "__main__":
    main()
