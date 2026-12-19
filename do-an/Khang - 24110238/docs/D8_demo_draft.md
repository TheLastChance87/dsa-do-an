# D8 — Kịch bản demo nhóm (bản nháp 3 phút)

Mục tiêu: minh họa MC1, MC2, TC1, TC2, TC3 và bằng chứng hiệu năng. Chỉ dùng dữ liệu giả lập; cần diễn tập trên CLI thật trước khi chốt. Tên người nói là phân công đề xuất.

Dữ liệu ban đầu: BN000001 An (urgency 2, seq 1), BN000002 Bình (5, 2), BN000003 Cường (3, 3), BN000004 Dũng (5, 4).

| Thời gian | Người nói | Thao tác / lời dẫn | Kết quả kỳ vọng |
|---|---|---|---|
| 0:00–0:20 | TV1 | Giới thiệu bài toán, 3 tầng, 2 cấu trúc trọng tâm | CLI gọi Engine, không truy vấn CSV |
| 0:20–0:40 | TV1 | find(BN000003), rồi find(BN000999) (MC1) | Cường; không tồn tại |
| 0:40–1:00 | TV2 | call_next() (MC2), Bình và Dũng cùng mức 5 | Bình được gọi trước do seq nhỏ hơn; Bình không còn trong tập chờ |
| 1:00–1:20 | TV5 | update_urgency(BN000001, 5) (TC1) | An được nâng lên 5, giữ seq 1, đứng trước Dũng |
| 1:20–1:55 | TV3 | leave(BN000001) (TC2), find(BN000001), call_next() | An rời, tìm không thấy; Dũng được gọi, không gọi nhầm An; giải thích đồng bộ hash/heap và map vị trí |
| 1:55–2:15 | TV4 | latest(10) (TC3) | Dũng, Bình (mới nhất trước); An không xuất hiện |
| 2:15–2:50 | TV5 | Hiện bảng/biểu đồ benchmark 10k/100k | Điền số liệu thật khi có; so sánh baseline, giải thích xu hướng và ngoại lệ |
| 2:50–3:00 | TV1 | Kết luận, nêu đánh đổi bộ nhớ/đồng bộ | Tóm tắt lợi ích và giới hạn |

Không thêm thao tác khác giữa các bước nếu không cập nhật kết quả kỳ vọng. CLI TV4 đã có mục 6 cho latest(10). Script demo_tv3.py dùng RecentBuffer thật và Hash/Heap giả lập; chưa thay thế demo chính thức. Chuẩn bị dữ liệu nhỏ để thao tác nhanh và kết quả benchmark đã chạy thật trước buổi trình bày. Không đọc kết quả dự kiến như thể đã chạy thành công. Bảo vệ cá nhân là phần riêng, theo đề khoảng 2,5 phút/người.
