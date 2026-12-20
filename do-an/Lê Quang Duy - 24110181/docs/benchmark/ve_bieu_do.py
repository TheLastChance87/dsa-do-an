"""
ve_bieu_do.py - Vẽ biểu đồ so sánh bản ngây thơ và bản dùng CTDL từ kết quả benchmark của TV5.

Số liệu là của TV5 (Ân): do-an/An - 24110156/bench/results_tv5.csv, sinh bởi bench/benchmark.py.
Cột: impl,n,operation,ops_per_run,repeats,mean_us,median_us. Biểu đồ dùng median_us.

Chạy (cần matplotlib):  python ve_bieu_do.py [file_csv] [file_png]
Mặc định đọc file kết quả trong thư mục của Ân và ghi bieu_do_benchmark.png cùng thư mục này.
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DO_AN = os.path.join(HERE, "..", "..", "..")
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DO_AN, "An - 24110156", "bench", "results_tv5.csv")
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "bieu_do_benchmark.png")

OPS = [("find", "Tìm theo mã (MC1)"),
       ("call_next", "Gọi ca tiếp theo (MC2)"),
       ("update_priority", "Đổi mức khẩn (TC1)")]
IMPLS = [("naive_list", "Bản ngây thơ (list, quét hết)", "#B0B7C3"),
         ("engine_heap_hash", "Bản dùng CTDL (Hash table + Heap)", "#2F6FDE")]
SIZES = (10000, 100000)

with open(src, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
val = {(r["impl"], int(r["n"]), r["operation"]): float(r["median_us"]) for r in rows}

fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
for ax, (op, title) in zip(axes, OPS):
    xs = [0, 1]
    w = 0.36
    for j, (impl, lab, col) in enumerate(IMPLS):
        ys = [val[(impl, n, op)] for n in SIZES]
        bars = ax.bar([x + (j - 0.5) * w for x in xs], ys, w, color=col, label=lab)
        for b, y in zip(bars, ys):
            ax.text(b.get_x() + b.get_width() / 2, y * 1.12,
                    f"{y:,.1f}".replace(",", "."), ha="center", fontsize=9)
    ax.set_yscale("log")
    ax.set_xticks(xs, ["10.000", "100.000"])
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("Số bệnh nhân")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", which="major", alpha=0.3)
    ax.set_ylim(1, 20000)
axes[0].set_ylabel("Thời gian / 1 thao tác (µs, thang log)")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(dst, dpi=200)
print("Đã ghi", dst)
