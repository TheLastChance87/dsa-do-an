# Biên bản họp nhóm

## Buổi 1 – ngày 20/12/2026 (chốt nền tảng chung)

**Thành viên:** Lê Minh Hậu (TV1), Bùi Sĩ Khang (TV3), … (điền nốt các thành viên còn lại).

**Đã thống nhất:**
- Ngôn ngữ cài đặt: Python.
- Mỗi thành viên làm trong thư mục riêng `do-an/<Tên> - <MSSV>/`, đẩy lên nhánh riêng, không sửa file của nhau.
- Giao diện hash table: `put(key, value)`, `get(key)` (không có thì trả `None`), `remove(key)` (trả về giá trị vừa xóa, không có thì trả `None`), `values()`.
- Khóa của hash table là chuỗi mã bệnh nhân.

**Đề xuất chốt, chờ các thành viên xác nhận:**
- Thang mức khẩn cấp: 1–5 (5 là khẩn cấp nhất), khớp với Engine và dữ liệu mẫu hiện có. Hậu đã đề xuất trong nhóm ngày 20/12/2026.

**Tiến độ ngày 20/12/2026:**
- TV1 (Hậu): hash table xong, đã đẩy lên nhánh `tv1-hash-table`.
- TV3 (Khang): Engine bản nháp đã có.
- TV4: dữ liệu, lưu file, danh sách vừa khám và CLI đã đẩy lên nhánh `tv4`; đã ghép thử với Engine và hash table, chạy 10.000 bệnh nhân ổn.
- Còn thiếu: heap của TV2 (push, pop, update_urgency, remove, kèm tên lớp và tên file để TV4 sửa CLI) và số liệu đo thời gian của TV5 (bản ngây thơ và bản dùng cấu trúc, ở 10.000 và 100.000 bệnh nhân).

**Người nhận vai (theo tin nhắn nhóm, cần kiểm tra lại):** TV2 là Ngọc Thịnh, TV5 là Thiên Ân.

**Việc tiếp theo:**
| Việc | Người làm | Hạn |
|---|---|---|
| Hash table và test | TV1 | Xong, chờ nhóm xem |
| Heap, hàm cập nhật mức khẩn và xóa theo mã | TV2 | … |
| Engine | TV3 | Bản nháp đã có |
| Dữ liệu 10.000 và 100.000, đọc/ghi CSV, danh sách vừa khám | TV4 | … |
| Test tích hợp, đo hiệu năng | TV5 | … |
| Nháp D2 | TV1 | Có bản nháp, chờ nhóm duyệt |

## Buổi 2 – (ngày …)

(Điền khi họp.)
