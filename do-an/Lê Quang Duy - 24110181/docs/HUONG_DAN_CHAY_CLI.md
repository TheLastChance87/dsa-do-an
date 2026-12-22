# Hướng dẫn chạy CLI hàng đợi phòng khám (TV4)

CLI là tầng giao diện. Nó nạp CSV qua `storage.py`, đưa từng bệnh nhân cho Engine (TV3) dùng HashTable (TV1), Heap (TV2) và RecentBuffer (TV4), rồi khi thoát thì lưu danh sách còn chờ ra CSV. Mọi lệnh dưới đây đã chạy thử trên `main` ngày 21/12/2026.

## 1. Chuẩn bị

- Python 3.10 trở lên (đã thử với 3.15). Không cần cài thư viện ngoài.
- Clone repo và đứng ở **thư mục gốc repo** (`dsa-do-an`). CLI tự tìm code của TV1, TV2, TV3 trong `do-an/`, nên giữ nguyên tên các thư mục thành viên.

```powershell
cd dsa-do-an
git pull
```

## 2. Lệnh chạy

```text
python "do-an/Lê Quang Duy - 24110181/src/cli.py" [file_nạp] [file_lưu]
```

- `file_nạp`: CSV để nạp lúc khởi động. Bỏ trống thì dùng `data/patients_10k.csv`.
- `file_lưu`: CSV ghi ra khi chọn `0`. Bỏ trống thì ghi `data/patients_saved.csv`. Nên luôn lưu ra file khác file nạp để không ghi đè dữ liệu gốc.

Các lệnh hay dùng (chạy từ gốc repo):

```powershell
python "do-an/Lê Quang Duy - 24110181/src/cli.py" "do-an/Lê Quang Duy - 24110181/data/demo.csv" demo_saved.csv
```

```powershell
python "do-an/Lê Quang Duy - 24110181/src/cli.py" "do-an/Lê Quang Duy - 24110181/data/patients_10k.csv" saved_10k.csv
```

```powershell
python "do-an/Lê Quang Duy - 24110181/src/cli.py" "do-an/Lê Quang Duy - 24110181/data/patients_100k.csv" saved_100k.csv
```

Bộ 10k nạp gần như tức thì, bộ 100k mất khoảng 2 giây. Các file `*_saved.csv` là file tạm, không cần commit.

## 3. Menu

| Phím | Chức năng | Nhập thêm | Hàm Engine được gọi |
|---|---|---|---|
| 1 | Thêm bệnh nhân | Mã, họ tên, mức khẩn 1–5 | `add` (seq tự cấp = seq lớn nhất + 1) |
| 2 | Gọi ca tiếp theo | | `call_next` |
| 3 | Tìm theo mã | Mã | `find` |
| 4 | Đổi mức khẩn | Mã, mức khẩn mới 1–5 | `update_urgency` |
| 5 | Rời hàng đợi (hủy lượt) | Mã | `leave` |
| 6 | Xem danh sách vừa khám | | `latest(10)`, người mới nhất ở trên |
| 0 | Lưu và thoát | | `waiting_records` rồi `storage.save` |

Quy tắc ưu tiên: mức khẩn lớn hơn được gọi trước (5 khẩn nhất). Cùng mức khẩn thì ai có `seq` nhỏ hơn (đến trước) được gọi trước.

CLI tự kiểm tra dữ liệu nhập: mức khẩn không phải số 1–5 thì hỏi lại, mã để trống thì hỏi lại, mã trùng thì báo "Không thêm được". **Dữ liệu chỉ được lưu khi chọn `0`**; tắt ngang cửa sổ thì các thay đổi trong phiên bị mất.

## 4. Định dạng CSV

```csv
id,name,urgency,seq
BN000001,Nguyễn Văn An,2,1
```

Bốn cột bắt buộc theo đúng tên trên, mã hóa UTF-8. `urgency` là số 1–5, `seq` là số thứ tự đến, bắt đầu từ 1. Dòng trùng mã sẽ bị bỏ qua và CLI báo số dòng bỏ qua. File thiếu cột thì báo lỗi "File thiếu cột". Thứ tự dòng trong file lưu ra không theo ưu tiên, vì thứ tự gọi do Heap quyết định khi nạp lại.

## 5. CSV demo và kịch bản demo

File `data/demo.csv` có 16 bệnh nhân, sắp theo thứ tự đến chứ không theo mức khẩn, để thấy rõ Engine tự chọn ca:

| Mức khẩn | Bệnh nhân (seq) | Thứ tự gọi nếu không thao tác gì |
|---|---|---|
| 5 | Bình (2), Dung (4), Hoa (8) | 1–3 |
| 4 | Giang (6), Lan (10), Phúc (13) | 4–6 |
| 3 | Cường (3), Hùng (7), Ngọc (12), Trang (16) | 7–10 |
| 2 | An (1), Khoa (9), Quỳnh (14) | 11–13 |
| 1 | Em (5), Minh (11), Sơn (15) | 14–16 |

Chạy:

```powershell
python "do-an/Lê Quang Duy - 24110181/src/cli.py" "do-an/Lê Quang Duy - 24110181/data/demo.csv" demo_saved.csv
```

Kịch bản (đã chạy thử, kết quả đúng như cột cuối):

| Bước | Gõ | Minh họa | Kết quả trên màn hình |
|---|---|---|---|
| 1 | `3`, `BN000007` | Tìm theo mã (Hash Table) | Đặng Văn Hùng, mức 3, seq 7 |
| 2 | `3`, `BN000099` | Mã không tồn tại | Không tìm thấy mã này. |
| 3 | `2` | Gọi ca khẩn nhất | Trần Thị Bình (mức 5, seq 2) |
| 4 | `2` | Cùng mức 5 thì ai đến trước gọi trước | Phạm Thị Dung (mức 5, seq 4), chưa đến Hoa (seq 8) |
| 5 | `4`, `BN000001`, `5` | Đổi mức khẩn An từ 2 lên 5 | Đã cập nhật: An, mức 5, seq 1 |
| 6 | `2` | An vượt lên, đứng trước cả Hoa | Nguyễn Văn An (mức 5, seq 1) |
| 7 | `5`, `BN000008` | Hoa hủy lượt | Đã rời hàng đợi: Bùi Thị Hoa |
| 8 | `3`, `BN000008` | Hoa không còn trong hệ thống | Không tìm thấy mã này. |
| 9 | `2` | Không gọi nhầm Hoa, xuống mức 4 | Vũ Thị Giang (mức 4, seq 6) |
| 10 | `1`, `BN000017`, `Tạ Văn Tú`, `5` | Thêm ca cấp cứu mới | Đã thêm: Tạ Văn Tú, mức 5, seq 17 |
| 11 | `2` | Đến sau nhưng khẩn hơn nên được gọi ngay | Tạ Văn Tú |
| 12 | `6` | Danh sách vừa khám, mới nhất trước | Tú, Giang, An, Dung, Bình (không có Hoa) |
| 13 | `0` | Lưu và thoát | Đã lưu vào demo_saved.csv |

Sau bước 13, `demo_saved.csv` còn 11 bệnh nhân (16 + 1 thêm, trừ 5 đã gọi và 1 rời đi). Để chứng minh lưu rồi đọc lại đúng, chạy tiếp:

```powershell
python "do-an/Lê Quang Duy - 24110181/src/cli.py" demo_saved.csv demo_saved2.csv
```

Gõ `2` thì người được gọi là Ngô Thị Lan (mức 4, seq 10), đúng người kế tiếp của phiên trước. Gõ `0` để thoát.

Mẹo khi demo: chạy thử một lần trước giờ báo cáo, và xóa `demo_saved.csv`, `demo_saved2.csv` sau khi xong.

## 6. Chạy kiểm thử

Kiểm thử riêng của TV4 (storage, recent, gen_data, CLI với engine giả và với Engine thật), chạy trong thư mục TV4:

```powershell
cd "do-an/Lê Quang Duy - 24110181"
python -m unittest discover -s tests -v
```

Kiểm thử tích hợp toàn hệ thống của TV3, chạy từ gốc repo:

```powershell
python "do-an/Khang - 24110238/tests/check_integration.py"
```

## 7. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `ModuleNotFoundError: engine` (hoặc `hash_table`, `heap`) | Chưa `git pull` bản mới, hoặc đổi tên thư mục thành viên. Giữ nguyên tên thư mục trong `do-an/`. |
| `Không nạp được file: ...` lúc khởi động | Sai đường dẫn, hoặc file sai định dạng (thông báo ghi rõ cột hay dòng bị lỗi). Đường dẫn có dấu cách thì đặt trong ngoặc kép. |
| Tiếng Việt hiển thị lỗi font trên Windows | Dùng Windows Terminal hoặc PowerShell mới, hoặc chạy `chcp 65001` trước. |
| `Không lưu được: ...` khi chọn `0` | File lưu đang mở trong Excel. Đóng file rồi chọn `0` lại, dữ liệu trong phiên vẫn còn. |
| Thay đổi trong phiên bị mất | Phải thoát bằng `0` thì mới lưu. |
