# D8 — Kịch bản demo nhóm (bản nháp 3 phút)

Mục tiêu: minh họa MC1, MC2, TC1, TC2, TC3 và bằng chứng hiệu năng. Dùng dữ liệu giả lập. Luồng dưới đây đã chạy trên CLI thật của TV4 với đủ module. Tên người nói là phân công đề xuất.

Dữ liệu ban đầu: BN000001 An (urgency 2, seq 1), BN000002 Bình (5, 2), BN000003 Cường (3, 3), BN000004 Dũng (5, 4).

| Thời gian | Người nói | Thao tác / lời dẫn | Kết quả kỳ vọng |
|---|---|---|---|
| 0:00–0:20 | TV1 | Giới thiệu bài toán, 3 tầng, 2 cấu trúc trọng tâm | CLI gọi Engine, không truy vấn CSV |
| 0:20–0:40 | TV1 | find(BN000003), rồi find(BN000999) (MC1) | Cường; không tồn tại |
| 0:40–1:00 | TV2 | call_next() (MC2), Bình và Dũng cùng mức 5 | Bình được gọi trước do seq nhỏ hơn; Bình không còn trong tập chờ |
| 1:00–1:20 | TV5 | update_urgency(BN000001, 5) (TC1) | An được nâng lên 5, giữ seq 1, đứng trước Dũng |
| 1:20–1:55 | TV3 | leave(BN000001) (TC2), find(BN000001), call_next() | An rời, tìm không thấy; Dũng được gọi, không gọi nhầm An; giải thích đồng bộ hash/heap và map vị trí |
| 1:55–2:15 | TV4 | latest(10) (TC3) | Dũng, Bình (mới nhất trước); An không xuất hiện |
| 2:15–2:50 | TV5 | Hiện bảng/biểu đồ benchmark 10k/100k | Dùng bảng TV5 ở D3, so sánh hai bản trên cùng quy mô và thao tác |
| 2:50–3:00 | TV1 | Kết luận, nêu đánh đổi bộ nhớ/đồng bộ | Tóm tắt lợi ích và giới hạn |

## Chuẩn bị chạy demo

Lưu nội dung sau thành `d8_demo.csv` ở gốc repository. Chạy CLI với một đường dẫn riêng cho dữ liệu sau demo.

```csv
id,name,urgency,seq
BN000001,An,2,1
BN000002,Bình,5,2
BN000003,Cường,3,3
BN000004,Dũng,5,4
```

```bash
python "do-an/Lê Quang Duy - 24110181/src/cli.py" d8_demo.csv d8_demo_saved.csv
```

Thao tác qua menu theo thứ tự **3 → 3 → 2 → 4 → 5 → 3 → 2 → 6 → 0**, nhập mã và mức khẩn theo bảng trên. Khi lưu xong, CSV đầu ra chỉ còn Cường. Phần bảo vệ cá nhân là phần riêng, theo đề khoảng 2,5 phút/người.

Luồng demo và đọc lại CSV đã đạt trên [commit `14e9c4b`](https://github.com/leminhhau-24110209/dsa-do-an/commit/14e9c4b98a610f28217b5b6e63e025ca93495058). Mở sẵn [benchmark TV5](https://github.com/leminhhau-24110209/dsa-do-an/blob/14e9c4b98a610f28217b5b6e63e025ca93495058/do-an/An%20-%2024110156/bench/results_tv5.csv) cho phần giải thích hiệu năng.
