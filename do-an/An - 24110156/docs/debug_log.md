# Nhật ký debug – TV5

> Điền khi gặp lỗi THẬT. Mỗi lỗi một khối, giữ nguyên mẫu dưới đây.

## Lỗi #1 – <tên ngắn>
- **Ngày / commit:** 
- **Triệu chứng:** (test nào fail, thông báo lỗi, input tái hiện)
- **Nguyên nhân gốc:** 
- **Cách phát hiện:** (test nào, in giá trị gì, debugger…)
- **Cách sửa:** (file/hàm, diff ngắn)
- **Test chống tái phát:** (tên test đã thêm)

## Lỗi đã gặp sẵn trong quá trình chuẩn bị (ứng viên ghi vào log nếu bạn thực sự gặp)
1. Nhóm lệch thang urgency (Khang tưởng 1–5 hay thang khác) -> thống nhất 1–5, 5 cao nhất; thêm test biên 1 và 5, test urgency 0/6.
2. File results.csv ban đầu là bảng benchmark, không phải dữ liệu bệnh nhân -> dùng patients_10k/100k.csv của TV4.
3. Cùng mức khẩn gọi sai thứ tự -> thiếu cột seq; test `same_urgency_respects_seq_not_insert_order`.
4. Chạy benchmark cục bộ từ nhánh, Heap/Hash chưa vào main -> chạy lại trên main khi nhóm chốt.
5. (nếu gặp) update_priority trên heap quên cập nhật vị trí trong bảng băm -> find trả sai chỗ.
