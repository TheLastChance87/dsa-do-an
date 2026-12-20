# TV5 – Test, benchmark, nhật ký debug, biện minh TC1

## Nội dung
- bench/naive.py: bản ngây thơ (list thường, find và call_next quét hết)
- bench/benchmark.py: đo find, call_next, update_priority ở 10k và 100k bệnh nhân
- bench/adapters.py: nối Engine của TV3 vào test và benchmark
- tests/test_engine.py: bộ test tự động chạy trên cả naive và Engine

## Cách chạy (từ thư mục gốc repo)
    pytest -q "do-an/An - 24110156/tests"

    py "do-an/An - 24110156/bench/benchmark.py" --data10k "do-an/Lê Quang Duy - 24110181/data/patients_10k.csv" --data100k "do-an/Lê Quang Duy - 24110181/data/patients_100k.csv" --out "do-an/An - 24110156/bench/results_tv5.csv"

## Lưu ý
- Heap thật chưa có trên main nên adapters.py tạm dùng FakeHeap (HEAP_MODE = "fake").
  Số đo benchmark chỉ có giá trị khi chuyển sang HEAP_MODE = "real".
- Dữ liệu dùng chung: patients_10k.csv và patients_100k.csv của TV4 (seed 42), urgency 1–5, 5 là khẩn nhất.