# Interface Python — đề xuất TV3 cần TV1/TV2 xác nhận

Python 3.9 trở lên; chạy theo cấu trúc src/ hiện tại của TV4. `Patient` là dataclass trong `src/patient.py`, dùng chung một lớp, không tạo lớp trùng tên. CSV gồm `id,name,urgency,seq`; dữ liệu mẫu có ID BN000001, urgency nguyên 1–5 (5 cao nhất), seq nguyên dương. Engine chỉ nhận ID chuỗi không rỗng, không có dấu cách ở đầu hoặc cuối; storage cắt dấu cách quanh ID khi đọc CSV.

## Hợp đồng các module

| Module | Hàm | Kết quả và điều kiện |
|---|---|---|
| TV1 Hash | put(id, patient) | Lưu đúng tham chiếu Patient; Engine đã kiểm tra không trùng ID; không cần giá trị trả về |
| TV1 Hash | get(id), remove(id) | Trả đúng đối tượng đã lưu, hoặc None nếu không có |
| TV1 Hash | values() | Iterable các Patient đang chờ, không yêu cầu thứ tự |
| TV2 Heap | push(patient) | Lưu cùng đối tượng với Hash; không cần giá trị trả về |
| TV2 Heap | pop(), remove(id) | Trả đúng đối tượng đã lưu, hoặc None nếu rỗng/không có |
| TV2 Heap | update_urgency(id, urgency) | Đọc mức cũ trước khi sửa, cập nhật đối tượng tại chỗ, sift và cập nhật map vị trí; trả đúng đối tượng hoặc None |
| TV4 RecentBuffer | push(patient), latest(n) | Thêm snapshot; đọc tối đa n ca, mới nhất trước; mặc định 10 ô |

Heap ưu tiên urgency lớn, hòa thì seq nhỏ. Map id -> vị trí cập nhật sau mọi swap; index 0 hợp lệ. Hash dùng cho map vị trí cần hỗ trợ giá trị số nguyên nếu TV2 dùng chung implementation. Cấu trúc thật không được thay bằng dict/list quét giả lập của tests. Tên lớp dự kiến HashTable và Heap theo CLI TV4; xác nhận hoặc viết adapter nếu API thật khác.

## API Engine (đã tương thích CLI TV4)

| Hàm | Trả về |
|---|---|
| Engine(index, heap, recent) | Các dependency ban đầu rỗng, chỉ Engine điều phối, đơn luồng |
| add(patient) | bool: True thêm thành công, False trùng ID |
| find(id) | Patient snapshot hoặc None |
| call_next() | Patient snapshot hoặc None nếu rỗng; xóa khỏi hash và heap, đưa snapshot vào recent |
| update_urgency(id, urgency) | Patient snapshot hoặc None; seq không đổi |
| leave(id) | Patient snapshot hoặc None; xóa cả hai cấu trúc, không thêm recent |
| latest(n=10) | list[Patient] snapshot, mới nhất trước |
| waiting_records() | list[Patient] snapshot để lưu CSV |

Input sai: ValueError, không thay đổi dữ liệu. Khi mutation phát sinh ngoại lệ, Engine chặn các thao tác tiếp theo (EngineConsistencyError), không rollback. Không lưu snapshot từ trạng thái hỏng; khởi tạo lại từ dữ liệu đã xác minh. CLI cần xử lý lỗi này ở biên ứng dụng. Engine không quét toàn bộ cấu trúc trên mỗi truy vấn; test kiểm tra invariant riêng. Guard không phát hiện mọi lỗi âm thầm trong dependency.

## Luồng dữ liệu
CLI gọi storage.load(file) -> list dict -> Patient -> Engine.add. Khi lưu, CLI gọi waiting_records -> dict -> storage.save(file, patients). Engine không gọi storage. Recent chỉ tồn tại trong phiên; seq cấp từ max của tập chờ khi nạp. Không khẳng định lịch sử khám hoặc seq bền vững qua mọi phiên.

## Việc cần xác nhận
TV1/TV2 gửi module thật, API, tên lớp, kiểu giá trị trả về; TV5 đo lại naive và engine thật cùng môi trường Python. Không dùng test doubles để benchmark. D2 chính thức và cặp xung đột cần nhóm duyệt.
