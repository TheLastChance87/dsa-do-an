# TV2 – Nguyễn Ngọc Thịnh (24110338)

Phần việc: Binary Max-Heap kèm map vị trí `id -> index` (MC2, TC1 và hỗ trợ TC2), bộ kiểm thử đơn vị + tích hợp, benchmark và phần tài liệu D3 cho TV2.

## Cấu trúc

- `src/heap.py`: lớp `Heap` tự cài (Binary Max-Heap 0-indexed theo `urgency` giảm dần, `seq` tăng dần; dùng `HashTable` tự cài của TV1 làm map vị trí `id -> index`).
- `tests/test_heap.py`: unit test cho mọi trường hợp biên (rỗng, index 0, hòa `urgency`, trùng mã, input sai, `remove` kích hoạt `sift_up`/`sift_down`, và 4.500 bước kiểm thử ngẫu nhiên đối chiếu mô hình chuẩn).
- `tests/test_integration_tv2.py`: kiểm thử tích hợp toàn hệ thống (TV1 `HashTable` + TV2 `Heap` + TV3 `Engine` + TV4 `RecentBuffer`/`storage`/`cli`) trên 3.000 thao tác ngẫu nhiên và cả 2 bộ CSV thật `patients_10k.csv`, `patients_100k.csv`.
- `bench/bench_heap.py`: đo thời gian thực tế (`pop + push`, `update_urgency`, `remove + push`) ở 10.000 và 100.000 bệnh nhân so với mảng không sắp xếp và mảng sắp xếp.
- `docs/D3_TV2.md`: biện minh thiết kế D3 cho MC2 & TC1 (7 tiêu chí, Q1–Q4, số liệu đo thực tế, đánh đổi).

## Thông tin tích hợp cho TV3 & TV4

- **Tên file:** `do-an/Thinh - 24110338/src/heap.py`
- **Tên lớp:** `Heap` (khớp sẵn với `from heap import Heap` trong `cli.py` của TV4 và `HeapPort` trong `engine.py` của TV3)
- **Khởi tạo:** `Heap()` (tự dùng `HashTable` của TV1 làm position map; cũng hỗ trợ `Heap(pos_map=...)` nếu muốn truyền ngoài)

## Giao diện

| Hàm | Kết quả |
|---|---|
| `push(patient)` | Lưu đúng tham chiếu `Patient` (không trả giá trị); trùng `id` báo `ValueError` |
| `pop()` | Trả `Patient` ưu tiên cao nhất (`urgency` lớn nhất, hòa thì `seq` nhỏ nhất), hoặc `None` nếu rỗng |
| `remove(key)` | Xóa và trả đúng đối tượng `Patient` theo `id` trong O(log n) kỳ vọng, hoặc `None` nếu không có |
| `update_urgency(key, urgency)` | Kiểm tra `urgency` nguyên `1–5`, cập nhật tại chỗ (giữ nguyên `seq`), sift lại và trả đúng đối tượng `Patient`, hoặc `None` nếu không có |
| `peek()` | Xem `Patient` đầu hàng đợi trong O(1), hoặc `None` nếu rỗng |
| `len(h)`, `key in h` | Số phần tử trong heap; kiểm tra mã có trong heap hay không |

## Chạy kiểm thử và benchmark

Từ thư mục `do-an/Thinh - 24110338`:

```bash
python -m unittest discover -s tests -v
python bench/bench_heap.py
```
