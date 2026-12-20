# TV1 – Lê Minh Hậu (24110209)

Phần việc: hash table (MC1), điều phối nhóm, nháp D2, đoạn D3 cho MC1, biên bản họp.

## Cấu trúc

- `src/hash_table.py`: hash table tự cài (mỗi ngăn là danh sách liên kết đơn, tự tăng số ngăn khi đầy).
- `tests/test_hash_table.py`: kiểm thử.
- `bench/bench_hash.py`: đo thời gian tra cứu và cập nhật so với quét tuyến tính và mảng sắp xếp.
- `docs/D2_nhap.md`, `docs/D3_MC1.md`, `docs/bien_ban_hop.md`.

## Chạy

Từ thư mục này:

```
python -m unittest discover -s tests -v
python bench/bench_hash.py
```

## Giao diện

| Hàm | Kết quả |
|---|---|
| `put(key, value)` | Không trả gì; trùng key thì ghi đè |
| `get(key)` | Giá trị đã lưu, hoặc `None` nếu không có |
| `remove(key)` | Giá trị vừa xóa, hoặc `None` nếu không có |
| `values()` | `list` các giá trị đang lưu (bản sao, không có thứ tự) |
| `len(h)`, `key in h` | Số phần tử; kiểm tra có key hay không |

Key phải là chuỗi (nếu không sẽ báo `TypeError`). Giá trị lưu là gì cũng được, kể cả số `0`.
