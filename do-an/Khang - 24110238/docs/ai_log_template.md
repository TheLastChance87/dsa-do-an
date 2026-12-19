# D7 — Nhật ký AI cá nhân TV3 (mẫu)

| Ngày | Công cụ | Mục đích và phần chịu ảnh hưởng | Kiểm chứng của chính tôi | Thay đổi sau kiểm chứng |
|---|---|---|---|---|
| 17/12/2026 | ChatGPT | Hỗ trợ lập kế hoạch, bản nháp D3, interface, Engine, test doubles, test và kịch bản demo | Chưa thực hiện; cần tự chạy, trace, đối chiếu D2 và module thật | Chưa thực hiện; tự điền sau khi rà soát |

Không tự nhận đã kiểm chứng chỉ vì AI đã chạy test. Cập nhật nhật ký sau mỗi lần sử dụng AI có ảnh hưởng tới sản phẩm.

## Gợi ý AI-audit để thực hiện thật

- Gợi ý cần kiểm tra: hash và heap lưu chung một Patient; Engine gọi heap.update_urgency trước khi tự sửa urgency.
- Cách kiểm tra: đọc code TV2, trace một ca tăng/giảm urgency, xem bản ghi hash và map vị trí, chạy test với module thật.
- Một giả định ẩn đã được nêu trong bản nháp: nếu TV2 lưu bản sao hoặc API trả bool thì kiểm tra identity của Engine sẽ không phù hợp. Đối chiếu với code thật trước khi kết luận.
- Kết quả phát hiện của nhóm: [điền sau khi kiểm tra thật].
- Thay đổi thực tế: [điền sau khi chỉnh sửa hoặc nêu lý do không cần đổi].

D6 và bài phản tư D7 cần dựa trên trải nghiệm thật; chưa viết thay khi chưa có thành phần để review hoặc quá trình thực hiện để phản tư.

## Lan ho tro bo sung (ghi nhan va tu kiem chung)

AI da chay lai bo test goc, bo sung test chuoi 3.000 thao tac, script demo, run_all.py va file .bat. Ket qua moi truong AI: 16 test pass va demo pass tren module gia lap. Sinh vien can tu xem code, doi chieu interface va ghi ket qua kiem chung cua minh; khong tu nhan da chay tren Windows neu chua chay.

## Cập nhật phiên bản thuần Python — 18/12/2026
AI chỉnh Engine, hợp đồng Python, D3/D8, gộp lại test và bổ sung kiểm thử lỗi ghi dở; chạy 46 test và demo thành công trong môi trường AI. TV3 cần tự kiểm chứng phiên bản này, đối chiếu mã nguồn TV1/TV2 khi nhận được, và ghi kết quả thực tế của mình. Không xem kết quả giả lập là benchmark.
