# D3 – Phần MC2 & TC1: hàng đợi ưu tiên và cập nhật mức khẩn cấp (TV2)

**Người phụ trách:** TV2 – Nguyễn Ngọc Thịnh (24110338)  
**Phạm vi:** MC2 (truy xuất ca khẩn cấp nhất), TC1 (cập nhật mức khẩn cấp theo mã), hỗ trợ TC2 (xóa bệnh nhân bất kỳ theo mã) thông qua Binary Max-Heap kết hợp map vị trí `id -> index`.

---

## 1. Bài toán và cách hệ thống được dùng

- **Quy tắc ưu tiên (MC2):** Mỗi lần gọi ca tiếp theo phải trả đúng bệnh nhân có `urgency` lớn nhất (thang nguyên `1–5`, mức `5` khẩn cấp nhất). Nếu nhiều bệnh nhân cùng `urgency`, người có `seq` nhỏ hơn (đến trước) được gọi trước.
- **Cập nhật mức khẩn cấp (TC1):** Nhận `(id, new_urgency)` (`1–5`). Nếu bệnh nhân đang chờ, cập nhật `urgency` tại chỗ (giữ nguyên `seq` ban đầu và giữ nguyên tham chiếu `Patient` dùng chung với Hash Table của TV1) và điều chỉnh vị trí trong thứ tự ưu tiên ngay lập tức. Nếu `id` không có trong hàng đợi thì trả `None`, không làm thay đổi dữ liệu.
- **Xóa bệnh nhân bất kỳ (hỗ trợ TC2):** Nhận `id`, loại đúng bệnh nhân đó khỏi hàng đợi ưu tiên (trả đối tượng đã xóa hoặc `None`), không cần quét toàn bộ hàng đợi.
- **Quy mô:** `10.000` đến `100.000` bệnh nhân đang chờ, các thao tác `push`, `pop`, `update_urgency`, `remove` xen kẽ liên tục.

---

## 2. Các lựa chọn được xét

- **(a) Mảng không sắp xếp (quét tuyến tính):** `push` O(1), nhưng `pop`, `update_urgency` và `remove` theo `id` đều phải quét O(n).
- **(b) Mảng sắp xếp theo `(urgency, -seq)`:** lấy ca đầu ở cuối mảng O(1), nhưng mỗi lần `push` (chèn ca mới), `update_urgency` hoặc `remove` đều phải tìm/dịch phần tử O(n).
- **(c) Binary Max-Heap thuần (không có map vị trí):** `push` và `pop` đạt O(log n), nhưng `update_urgency(id, u)` và `remove(id)` vẫn phải quét tuyến tính O(n) để tìm vị trí của `id` trong mảng heap.
- **(d) Binary Max-Heap kết hợp map vị trí `id -> index` (dùng `HashTable` của TV1):** `peek` O(1); `push`, `pop`, `update_urgency(id, u)` và `remove(id)` đều đạt O(log n) kỳ vọng.

---

## 3. Bảng so sánh theo 7 tiêu chí

| Tiêu chí | (a) Mảng không sắp xếp | (b) Mảng sắp xếp theo ưu tiên | (c) Binary Heap thuần | (d) Binary Heap + position map |
|---|---|---|---|---|
| 1. Tìm theo key (`id`) | O(n) | O(n) | O(n) | O(1) trung bình (qua map vị trí) |
| 2. Tìm theo vị trí | O(1) theo chỉ số | O(1) theo chỉ số | O(1) chỉ số mảng (không phải hạng) | O(1) chỉ số mảng (không phải hạng) |
| 3. Chi phí thêm / xóa / đổi mức | Thêm O(1); xóa/đổi mức O(n) | O(n) do dịch phần tử | Thêm O(log n); xóa/đổi theo `id` O(n) | Thêm, xóa, đổi mức theo `id`: O(log n) kỳ vọng |
| 4. Duyệt theo thứ tự ưu tiên | O(n log n) | O(n) | O(n log n) | O(n log n) |
| 5. Truy vấn khoảng / láng giềng | O(n) | O(log n + k) theo ưu tiên | O(n) | O(n) |
| 6. Phần tử cực trị (MC2) | Tìm O(n) | Xem/pop cuối O(1) | Xem O(1); pop O(log n) | Xem O(1); pop O(log n) |
| 7. Tệ nhất so với trung bình | Luôn O(n) | Cập nhật luôn O(n) | Sift luôn O(log n); tìm `id` luôn O(n) | Sift O(log n); phụ thuộc chất lượng hàm băm của map vị trí (xấu nhất O(n log n) nếu đụng độ hàng loạt) |

Với MC2 và TC1/TC2, các tiêu chí quyết định là **tiêu chí 6 (lấy cực trị)**, **tiêu chí 3 (thêm/xóa/cập nhật theo `id`)** và **tiêu chí 7 (độ ổn định khi quy mô tăng)**. Hệ thống không yêu cầu duyệt toàn bộ hàng đợi theo thứ tự hay truy vấn khoảng ưu tiên.

---

## 4. Trả lời Q1–Q4

- **Q1: Có cần thứ tự toàn phần không?** Không. Phòng khám chỉ cần luôn lấy đúng 1 ca ưu tiên cao nhất (cực trị) và phản ánh ngay khi 1 bệnh nhân đổi mức khẩn hoặc rời hàng đợi, không cần xuất toàn bộ 100.000 bệnh nhân theo thứ tự sắp xếp.
- **Q2: Loại key và workload ra sao?** Khóa ưu tiên là cặp số nguyên `(urgency, seq)` (so sánh O(1)), còn thao tác TC1/TC2 lại định danh theo chuỗi `id`. Workload gồm `add`, `call_next`, `update_urgency`, `leave` xen kẽ liên tục nên cần giải quyết xung đột giữa tổ chức theo ưu tiên (MC2) và định vị theo `id` (TC1/TC2).
- **Q3: Có chấp nhận được trường hợp tệ nhất không?** Chấp nhận được trong phạm vi dữ liệu phòng khám. Phần sift của Binary Heap luôn chặn chặt ở O(log n) (tối đa ~17 bước với 100.000 bệnh nhân). Map vị trí dùng `HashTable` tự cài của TV1 (hàm băm đa thức nhân 31, tự nhân đôi số ngăn khi đầy), nên các lần `get`/`put` cập nhật chỉ số sau mỗi swap đạt O(1) trung bình.
- **Q4: Các yếu tố phi tiệm cận?** Mảng heap lưu liên tiếp trong bộ nhớ nên tính cục bộ (locality) tốt hơn cấu trúc nút rời; tuy nhiên mỗi lần `swap` trong heap phải cập nhật thêm 2 mục trong `HashTable` (`id -> index`), làm hằng số của một bước `sift` trong Python cao hơn so với `list.insert` viết bằng C ở quy mô nhỏ. Ngoài ra cần giữ chặt bất biến đồng bộ giữa mảng `_data` và `_pos` (đặc biệt chỉ số `0` là hợp lệ, chỉ `None` mới là không tồn tại).

---

## 5. Thiết kế cài đặt và bất biến

- **File & lớp:** `src/heap.py`, lớp `Heap`.
- **Cấu trúc nội bộ:**
  - `self._data`: mảng động 0-indexed lưu Binary Max-Heap (cha của `i` là `(i - 1) // 2`, con trái `2*i + 1`, con phải `2*i + 2`).
  - `self._pos`: dùng trực tiếp `HashTable` tự cài của TV1 ánh xạ `patient.id -> index` (không dùng `dict` hay `heapq` có sẵn).
- **Cơ chế thao tác:**
  - `push(patient)`: kiểm tra không trùng `id`, đưa vào cuối mảng, ghi `pos[id] = idx`, gọi `_sift_up(idx)`.
  - `pop()`: lấy `_data[0]`, xóa khỏi `_pos`, đưa phần tử cuối lên vị trí `0`, cập nhật `_pos[last.id] = 0`, gọi `_sift_down(0)`.
  - `update_urgency(key, urgency)`: kiểm tra `urgency` nguyên `1–5`; tra `idx = _pos.get(key)` (kiểm tra `idx is None`); đọc `old_urgency`, cập nhật `patient.urgency = urgency` tại chỗ (giữ nguyên `patient.seq` và cùng tham chiếu object); nếu tăng ưu tiên gọi `_sift_up(idx)`, nếu giảm gọi `_sift_down(idx)`.
  - `remove(key)`: tra `idx = _pos.get(key)`; đưa phần tử cuối vào `idx`, xóa `key` khỏi `_pos`, cập nhật `_pos[last.id] = idx`, rồi gọi `_sift_up(idx)` nếu lớn hơn cha hoặc `_sift_down(idx)` nếu ngược lại.
- **Bất biến được kiểm tra trong bộ test (`check_invariants`):**
  1. `len(_pos) == len(_data)`
  2. Với mọi `0 <= i < len(_data)`: `_pos.get(_data[i].id) == i`
  3. Với mọi `i > 0`: cha `(i - 1) // 2` không có ưu tiên thấp hơn con `i`.

---

## 6. Kết quả đo thực tế

Cách đo: `python bench/bench_heap.py`, Python 3.14.0, trung vị của 5 lần chạy (đơn vị: micro giây cho mỗi thao tác).

| n | Thao tác | Heap + pos_map (µs) | Mảng không sắp xếp (µs) | Mảng sắp xếp (µs) |
|---:|---|---:|---:|---:|
| 10.000 | `pop + push` (MC2) | 26,46 | 424,2 | 4,6 |
| 10.000 | `update_urgency` (TC1) | 4,09 | 89,0 | 334,7 |
| 10.000 | `remove + push` (TC2) | 9,16 | 149,1 | 303,2 |
| 100.000 | `pop + push` (MC2) | 33,18 | 5310,3 | 42,4 |
| 100.000 | `update_urgency` (TC1) | 4,59 | 1694,7 | 8950,0 |
| 100.000 | `remove + push` (TC2) | 9,03 | 2209,2 | 8709,7 |

**Nhận xét:**
- Khi `n` tăng 10 lần (10.000 → 100.000), `pop + push` của `Heap + pos_map` chỉ tăng khoảng **1,25 lần** (`26,46 → 33,18 µs`), khớp sát tỷ lệ lý thuyết `log2(100.000) / log2(10.000) ≈ 1,25`.
- Ở mốc **100.000 bệnh nhân**:
  - `Heap + pos_map` nhanh hơn **mảng không sắp xếp** khoảng **160 lần** ở `pop + push`, **369 lần** ở `update_urgency` và **245 lần** ở `remove + push`.
  - Mảng sắp xếp nhanh hơn ở `pop + push` tại `n = 10.000` (`4,6 µs` so với `26,46 µs`) do `list.insert` dùng `memmove` viết bằng C, nhưng chi phí tăng tuyến tính ~9,2 lần khi lên `100.000` (`42,4 µs`), đã chậm hơn Heap; còn với `update_urgency` và `remove + push`, mảng sắp xếp chậm hơn Heap lần lượt **~1.950 lần** và **~965 lần** ở `100.000`.

---

## 7. Quyết định, đánh đổi và phương án bị loại

**Quyết định:** Chọn **Binary Max-Heap kết hợp position map (`HashTable` TV1)** cho TV2 để giải quyết trọn vẹn xung đột **MC2–TC1** (và hỗ trợ TC2) ở mức O(log n) kỳ vọng cho mọi thao tác biến đổi.

**Đánh đổi đã chấp nhận:**
- Tốn thêm bộ nhớ O(n) cho bảng băm `id -> index` và thêm chi phí cập nhật map ở mỗi lần `swap`.
- Không hỗ trợ duyệt toàn bộ danh sách theo thứ tự ưu tiên trong O(n) hay truy vấn khoảng ưu tiên.
- Độ phức tạp của `remove`/`update_urgency` phụ thuộc vào chất lượng phân bố của `HashTable` TV1.

**Điều kiện khiến lựa chọn này không còn đúng:**
- Số bệnh nhân chờ rất nhỏ (vài chục người): mảng đơn giản gọn hơn và đủ nhanh.
- Cần xuất danh sách bệnh nhân theo thứ tự ưu tiên đầy đủ thường xuyên hoặc truy vấn theo khoảng ưu tiên: khi đó cần cây tìm kiếm cân bằng (balanced BST) kết hợp chỉ mục theo `id`.
- Yêu cầu cam kết độ trễ tệ nhất tuyệt đối không cho phép rủi ro đụng độ băm: cần thay map vị trí bằng cây cân bằng thay vì bảng băm.

**Phương án bị loại:**
- **Mảng không sắp xếp:** `pop` tốn ~5,3 ms ở 100.000 hồ sơ, tăng tuyến tính theo `n`.
- **Mảng sắp xếp:** chi phí dịch phần tử khi chèn và tìm/xóa theo `id` tăng theo `n` (~8,9 ms cho `update_urgency` ở 100.000 hồ sơ).
- **Binary Heap thuần không có map vị trí:** không đáp ứng được TC1 và TC2 ở quy mô lớn vì vẫn phải quét O(n) để tìm `id` trước khi sửa/xóa.
