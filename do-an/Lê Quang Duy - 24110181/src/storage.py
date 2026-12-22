"""
storage.py - Tầng persistence (lưu trữ).

Nhiệm vụ DUY NHẤT: đọc file CSV thành danh sách bệnh nhân, và ghi danh sách
bệnh nhân ra file CSV. Không tìm kiếm, không sắp xếp, không trả lời truy vấn
(theo Mục 7 của đề: persistence chỉ nạp và lưu).

Mỗi bệnh nhân là một dict: {"id": str, "name": str, "urgency": int, "seq": int}
"""
import csv

# Các cột bắt buộc, đúng thứ tự trong file (thống nhất trong docs/interface.md)
COLUMNS = ["id", "name", "urgency", "seq"]


def load(file):
    """Đọc file CSV, trả về list các dict bệnh nhân (giữ nguyên thứ tự dòng)."""
    patients = []
    # utf-8-sig: đọc được cả file có BOM do Excel lưu, file thường vẫn đọc như cũ
    with open(file, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        # File rỗng hoàn toàn: không có dòng tiêu đề -> trả về danh sách rỗng
        if reader.fieldnames is None:
            return patients
        # Kiểm tra thiếu cột: báo lỗi rõ ràng thay vì chạy sai về sau
        for col in COLUMNS:
            if col not in reader.fieldnames:
                raise ValueError("File thiếu cột: " + col)
        # Đọc từng dòng, đổi urgency và seq từ chuỗi sang số nguyên
        for row in reader:
            try:
                patients.append({
                    "id": row["id"].strip(),       # cắt dấu cách thừa
                    "name": row["name"].strip(),
                    "urgency": int(row["urgency"]),
                    "seq": int(row["seq"]),
                })
            except (AttributeError, TypeError, ValueError):   # thiếu ô (None) hoặc không phải số
                raise ValueError("Dòng %d: thiếu ô, hoặc urgency/seq không phải số nguyên" % reader.line_num)
    return patients


def save(file, patients):
    """Ghi list các dict bệnh nhân ra file CSV (dòng đầu là tiêu đề cột)."""
    with open(file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for p in patients:
            writer.writerow(p)
