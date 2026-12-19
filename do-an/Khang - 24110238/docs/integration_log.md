# Nhật ký tích hợp TV3

## Nguồn và kết quả
- tv4_buoc3.zip là bản mới nhất, thay cho bước 1/2; giữ nguyên storage.py, recent.py, cli.py, gen_data.py và các test TV4 (trừ đổi tên fixture patient tạm).
- Chạy lại nguyên bản TV4: 25/25 test đạt (7 storage, 8 recent, 10 CLI dùng FakeEngine).
- Tích hợp bản Engine Python cũ với CLI, Storage, RecentBuffer thật; Hash/Heap vẫn là double. Đổi import `.patient` sang `patient` để phù hợp CLI chạy dạng script. Lỗi thực tế: `tests/patient.py` đứng trước src trong sys.path do test_cli chèn path; lớp Patient thường bị import thay dataclass, làm `dataclasses.replace()` báo TypeError. Ba test tích hợp thất bại lần đầu. Đổi tên fixture tạm thành `patient_fixture_original.txt`, chạy lại: 29/29 đạt. Không sửa thuật toán TV4.
- 4 test mới: recent thật vượt dung lượng 10, CLI nạp/tìm/đổi/xóa/gọi/lưu thật, nạp 10k qua CLI và đối chiếu ca ưu tiên, kiểm tra CSV 100k (không nạp 100k vào Engine trong test này).

## Các điểm cần TV4/nhóm xử lý
- CLI Python `tao_engine()` vẫn cần tên lớp HashTable/Heap và module thật. Không sửa để giả vờ là hệ thống thật.
- CLI gọi find/leave/update với id rỗng có thể gặp ValueError; find/leave chưa bắt lỗi. Đề nghị kiểm tra id trước khi gọi; chưa sửa phần TV4.
- CSV chỉ lưu người đang chờ; recent không lưu qua restart, seq_max tính từ người đang chờ. Nếu cần sequence tăng xuyên phiên hoặc lịch sử khám bền vững, phải chốt bổ sung metadata; hiện chưa có yêu cầu đó.
- D3 TV4 mô tả đúng luồng CLI gọi hai tầng, nhưng đoạn sơ đồ mũi tên DSA -> persistence có thể gây hiểu nhầm; nên vẽ hai mũi tên độc lập từ CLI.

## Cập nhật bản thuần Python
- Gộp lại 16 test Engine từ TV3_ready, thêm 1 test lỗi ghi dở; giữ 29 test bản tích hợp.
- Engine chặn mọi thao tác sau ngoại lệ trong mutation; không rollback. Thử lỗi heap.push sau khi hash đã ghi.
- Không sửa thuật toán hoặc file nguồn TV4. Kết quả chạy mới xem python_test_run.txt.
