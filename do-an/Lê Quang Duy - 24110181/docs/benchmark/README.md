# Biểu đồ benchmark (TV4 vẽ, số liệu của TV5)

- `results_tv5_cua_An.csv`: bản sao kết quả benchmark của **TV5 (Ân)**, lấy từ `do-an/An - 24110156/bench/results_tv5.csv` (nhánh `tv5/engine-benchmark-results`, commit `37adf92`). Số liệu là của TV5, TV4 không đo lại.
- `ve_bieu_do.py`: script TV4 dùng để vẽ biểu đồ từ file trên (dùng cột `median_us`).
- `bieu_do_benchmark.png`: biểu đồ so sánh bản ngây thơ (list, quét hết) và bản dùng CTDL (Hash table + Heap) ở 10.000 và 100.000 bệnh nhân, trục thời gian thang log.

Vẽ lại:

    python ve_bieu_do.py

Trung vị, micro-giây / 1 thao tác (ngây thơ → CTDL):

| Thao tác | 10.000 | 100.000 |
|---|---|---|
| Tìm theo mã (MC1) | 116,6 → 3,1 | 1.277,4 → 3,2 |
| Gọi ca tiếp theo (MC2) | 460,5 → 71,8 | 5.857,0 → 84,9 |
| Đổi mức khẩn (TC1) | 211,3 → 15,5 | 1.337,5 → 10,4 |
