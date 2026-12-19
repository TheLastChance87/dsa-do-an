# TV3 — Bùi Sĩ Khang (24110238)

Phần đồ án Python: Engine điều phối và duy trì đồng bộ, TC2, kiểm thử, tài liệu thiết kế. Mã nguồn và bản nháp được phát triển với hỗ trợ ChatGPT; cần sinh viên kiểm chứng và giải trình theo quy định môn học.

Chạy từ thư mục này: `python -m unittest discover -s tests -v`.

- `src/`: Engine và mô hình Patient đề xuất dùng chung.
- `tests/`: kiểm thử độc lập bằng test doubles, không phải Hash table/Heap thật.
- `docs/`: D3, D8 và interface là bản nháp/đề xuất; nhật ký và kết quả kiểm thử ghi rõ phạm vi.
- `python_test_run_full_reference.txt`: kết quả tham chiếu của bộ tích hợp trước đây, bao gồm module TV4; không phải kết quả chạy riêng thư mục này.

Không sao chép code/dữ liệu riêng của TV4 hoặc benchmark gốc của TV5. Chờ tích hợp module thật của TV1, TV2 và thống nhất interface trước khi merge vào hệ thống chung.
