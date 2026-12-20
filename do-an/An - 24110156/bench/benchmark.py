"""Đo find / call_next / update_priority trên 10k và 100k bệnh nhân.
Dùng chung file CSV của TV4:  id,name,urgency,seq   (sinh bởi gen_data.py seed 42)

Chạy:
  python bench/benchmark.py --data10k PATH/patients_10k.csv --data100k PATH/patients_100k.csv --out results_tv5.csv
Mỗi phép đo lặp --repeats lần, lấy trung bình (và median). Đơn vị: micro-giây / 1 thao tác.
"""
import argparse, csv, os, random, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bench.adapters import IMPLS


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [(r["id"], r["name"], int(r["urgency"]), int(r["seq"])) for r in csv.DictReader(f)]


def build(factory, rows):
    q = factory()
    for pid, name, u, seq in rows:
        q.add(pid, name, u, seq)
    return q


def time_op(factory, rows, op, k, rng):
    """Trả về (giây tổng cho k thao tác). Dựng cấu trúc NGOÀI vùng đo."""
    ids = [r[0] for r in rows]
    q = build(factory, rows)
    if op == "find":
        targets = [rng.choice(ids) for _ in range(k)]
        t0 = time.perf_counter()
        for t in targets:
            q.find(t)
        return time.perf_counter() - t0
    if op == "call_next":
        t0 = time.perf_counter()
        for _ in range(k):
            q.call_next()
        return time.perf_counter() - t0
    if op == "update_priority":
        targets = [(rng.choice(ids), rng.randint(1, 5)) for _ in range(k)]
        t0 = time.perf_counter()
        for pid, u in targets:
            q.update_priority(pid, u)
        return time.perf_counter() - t0
    raise ValueError(op)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data10k", required=True)
    ap.add_argument("--data100k", required=True)
    ap.add_argument("--out", default="results_tv5.csv")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--ops", type=int, default=200, help="số thao tác mỗi lần đo")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    datasets = {10_000: load(a.data10k), 100_000: load(a.data100k)}
    out = []
    for name, factory in IMPLS.items():
        for n, rows in datasets.items():
            for op in ("find", "call_next", "update_priority"):
                samples = []
                for r in range(a.repeats):
                    rng = random.Random(a.seed + r)
                    samples.append(time_op(factory, rows, op, a.ops, rng) / a.ops * 1e6)
                row = dict(impl=name, n=n, operation=op, ops_per_run=a.ops, repeats=a.repeats,
                           mean_us=round(statistics.mean(samples), 3),
                           median_us=round(statistics.median(samples), 3))
                out.append(row)
                print(row)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    print("Đã ghi", a.out)


if __name__ == "__main__":
    main()
