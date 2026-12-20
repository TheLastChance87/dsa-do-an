"""Đo thời gian tra cứu theo mã (MC1): hash table tự cài so với quét tuyến tính
và mảng sắp xếp + tìm kiếm nhị phân. Chạy: python bench_hash.py"""
import bisect
import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from hash_table import HashTable  # noqa: E402

SIZES = [10_000, 100_000]
REPEATS = 5


def make_ids(n):
    return ["BN%06d" % i for i in range(1, n + 1)]


def time_lookups(func, keys):
    """Trả về thời gian trung bình (micro giây) cho một lần tra cứu."""
    t0 = time.perf_counter()
    for k in keys:
        func(k)
    return (time.perf_counter() - t0) / len(keys) * 1e6


def median_of(func, keys):
    return statistics.median(time_lookups(func, keys) for _ in range(REPEATS))


def update_cost(n, rng):
    """Chi phí thêm rồi xóa một bản ghi (micro giây cho mỗi cặp thêm+xóa)."""
    ids = make_ids(n)
    h = HashTable()
    for k in ids:
        h.put(k, 0)
    sorted_keys = list(ids)

    new_keys = ["NEW%07d" % rng.randrange(10_000_000) for _ in range(5_000)]
    new_keys = list(dict.fromkeys(new_keys))  # bỏ trùng
    old_keys = [rng.choice(ids) for _ in range(len(new_keys))]
    old_keys = list(dict.fromkeys(old_keys))
    m = min(len(new_keys), len(old_keys))
    new_keys, old_keys = new_keys[:m], old_keys[:m]

    t0 = time.perf_counter()
    for nk, ok in zip(new_keys, old_keys):
        h.put(nk, 0)
        h.remove(ok)
    t_hash = (time.perf_counter() - t0) / m * 1e6

    t0 = time.perf_counter()
    for nk, ok in zip(new_keys, old_keys):
        bisect.insort(sorted_keys, nk)
        i = bisect.bisect_left(sorted_keys, ok)
        if i < len(sorted_keys) and sorted_keys[i] == ok:
            del sorted_keys[i]
    t_sorted = (time.perf_counter() - t0) / m * 1e6
    return t_hash, t_sorted


def main():
    if hasattr(sys.stdout, "reconfigure"):  # để in tiếng Việt trên console Windows
        sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(12345)
    print("| n | Hash table tự cài (µs/lần) | Quét tuyến tính (µs/lần) | Sorted array + bisect (µs/lần) |")
    print("|---|---|---|---|")
    for n in SIZES:
        ids = make_ids(n)
        records = [(k, i) for i, k in enumerate(ids)]  # (mã, dữ liệu)

        h = HashTable()
        for k, v in records:
            h.put(k, v)

        sorted_records = sorted(records)
        sorted_keys = [k for k, _ in sorted_records]

        def hash_get(k):
            return h.get(k)

        def linear_get(k):
            for key, v in records:
                if key == k:
                    return v
            return None

        def bisect_get(k):
            i = bisect.bisect_left(sorted_keys, k)
            if i < len(sorted_keys) and sorted_keys[i] == k:
                return sorted_records[i][1]
            return None

        keys_fast = [rng.choice(ids) for _ in range(20_000)]
        keys_slow = [rng.choice(ids) for _ in range(50)]

        # kiểm tra cả ba cho cùng kết quả
        for k in keys_slow:
            assert hash_get(k) == linear_get(k) == bisect_get(k)

        t_hash = median_of(hash_get, keys_fast)
        t_linear = median_of(linear_get, keys_slow)
        t_bisect = median_of(bisect_get, keys_fast)
        print("| %s | %.2f | %.1f | %.2f |" % (format(n, ","), t_hash, t_linear, t_bisect))

    print()
    print("| n | Hash: thêm + xóa (µs/cặp) | Sorted array: thêm + xóa (µs/cặp) |")
    print("|---|---|---|")
    for n in SIZES:
        t_h, t_s = update_cost(n, rng)
        print("| %s | %.2f | %.2f |" % (format(n, ","), t_h, t_s))


if __name__ == "__main__":
    main()
