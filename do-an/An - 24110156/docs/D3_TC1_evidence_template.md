## D3 – Biện minh TC1 (cập nhật mức khẩn cấp) – phần của TV5

### 1. Bằng chứng hiệu năng (số đo từ benchmark của chính mình)
Môi trường: <CPU/RAM/Python>, dữ liệu patients_10k/100k.csv (seed 42), mỗi phép đo lặp <R> lần lấy trung bình.

| Cấu trúc | Thao tác | n=10k (µs/op) | n=100k (µs/op) | Tỉ lệ 100k/10k |
|---|---|---|---|---|
| naive list | update_priority | <...> | <...> | <~x> |
| Engine (Heap+Hash) | update_priority | <...> | <...> | <~y> |
| naive list | find / call_next | ... | ... | ... |

### 2. Độ phức tạp đối chiếu
- Naive: tìm O(n) + sửa O(1) = **O(n)** -> n tăng 10x thì thời gian ~10x (khớp số đo: <x>).
- Heap + bảng băm (id -> vị trí): find O(1) kỳ vọng + sift-up/down **O(log n)** -> n tăng 10x chỉ tăng ~1.2x (log₂10⁵/log₂10⁴ ≈ 1.25) (khớp số đo: <y>).
- Phải bảo trì bảng băm khi đổi chỗ trong heap: chi phí hằng số nhưng là nguồn lỗi chính (xem debug_log).

### 3. Kết luận cho TC1
<Dẫn số: update_priority nhanh hơn <z> lần ở 100k; điều kiện khiến lựa chọn đổi: ví dụ nếu 99% thao tác là find và hiếm khi update thì ... >
### 4. Hạn chế
Python thuần, đo bằng perf_counter, nhiễu hệ điều hành; so sánh tỉ lệ đáng tin hơn giá trị tuyệt đối.
