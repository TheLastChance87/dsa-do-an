"""Vẽ biểu đồ từ results_tv5.csv. Chạy: py make_chart.py <đường_dẫn_results_tv5.csv>"""
import csv, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = sys.argv[1] if len(sys.argv) > 1 else "results_tv5.csv"
rows = list(csv.DictReader(open(path, encoding="utf-8")))
val = {(r["impl"], int(r["n"]), r["operation"]): float(r["mean_us"]) for r in rows}
ops = [("find", "find (tìm theo id)"), ("call_next", "call_next (gọi ca tiếp theo)"),
       ("update_priority", "update_priority (đổi mức khẩn)")]
impls = [("naive_list", "Bản ngây thơ (list)", "#9aa5b1"), ("engine_heap_hash", "Engine (Heap + Hash)", "#1f77b4")]
ns = [10000, 100000]

fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), dpi=200)
for ax, (op, title) in zip(axes, ops):
    w = 0.36
    for i, (impl, label, color) in enumerate(impls):
        ys = [val[(impl, n, op)] for n in ns]
        xs = [j + (i - 0.5) * w for j in range(2)]
        bars = ax.bar(xs, ys, w, label=label, color=color)
        for b, y in zip(bars, ys):
            ax.text(b.get_x() + b.get_width() / 2, y * 1.12, f"{y:,.1f}".rstrip("0").rstrip("."),
                    ha="center", va="bottom", fontsize=8)
    ax.set_yscale("log")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["10.000", "100.000"])
    ax.set_xlabel("Số bệnh nhân (n)")
    ax.set_title(title, fontsize=10)
    ax.set_ylim(1, 5e4)
    ax.grid(axis="y", alpha=.3)
axes[0].set_ylabel("Thời gian trung bình mỗi thao tác (µs, thang log)")
axes[0].legend(fontsize=8, loc="upper left")
fig.suptitle("Benchmark 10k và 100k bệnh nhân: bản ngây thơ so với Engine", fontsize=12)
fig.tight_layout()
fig.savefig("benchmark_chart.png")
print("OK benchmark_chart.png")
