# Nhật ký tích hợp TV3

## Xác minh main ngày 21/12/2026

- Nguồn chạy: [main tại `14e9c4b`](https://github.com/leminhhau-24110209/dsa-do-an/commit/14e9c4b98a610f28217b5b6e63e025ca93495058). Mã Python lấy theo commit này. Hai CSV tái tạo từ bộ sinh seed 42 của TV4 và khớp dấu kiểm nội dung với bản Raw trên GitHub sau khi chuẩn hóa xuống dòng.
- Script TV3 chạy với đường dẫn mặc định. HashTable TV1, Heap TV2, Engine TV3 và CLI, storage, RecentBuffer TV4 đều được nạp từ các thư mục của nhóm.
- Tích hợp 10k và 100k đều đạt. Sau chuỗi thao tác, lưu và đọc lại được 9.988 và 99.988 bệnh nhân đang chờ. Cả hai lượt kiểm tra đều qua kiểm tra trạng thái heap và map vị trí sau thao tác.
- CLI chạy trực tiếp với cả hai CSV. Sau khi tìm, đổi mức khẩn, gọi một ca và xem recent, đọc lại được 9.999 và 99.999 dòng. Luồng D8 với bốn bệnh nhân cũng đạt và CSV sau demo còn đúng Cường.
- Chạy kiểm tra nhanh script benchmark TV5 với 10 thao tác, 1 lượt trên mỗi tổ hợp, đủ hai cấu hình và 12 dòng kết quả. Báo cáo dùng [số liệu TV5 công bố](https://github.com/leminhhau-24110209/dsa-do-an/blob/14e9c4b98a610f28217b5b6e63e025ca93495058/do-an/An%20-%2024110156/bench/results_tv5.csv) gồm 200 thao tác mỗi lượt và 5 lượt.

Từ gốc repo, chạy kiểm thử tích hợp bằng lệnh:

```bash
python "do-an/Khang - 24110238/tests/check_integration.py"
```

## Nhật ký các lượt thử trước khi ghép đủ module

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
