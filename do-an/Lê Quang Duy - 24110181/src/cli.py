"""
cli.py - Tầng presentation (giao diện dòng lệnh).

CLI chỉ làm 3 việc:
  1. Nhận lệnh và kiểm tra dữ liệu nhập (ví dụ urgency phải là số 1–5).
  2. Gọi hàm của Engine (tầng DSA core) để xử lý.
  3. In kết quả ra màn hình.
CLI KHÔNG tự tìm, tự sắp xếp hay tự chọn ca khẩn nhất (Mục 7.1 của đề).

Luồng nạp/lưu (theo interface_proposal.md của TV3):
  - Khởi động: storage.load(file) trả list dict -> đổi mỗi dict thành Patient
               -> engine.add(patient).
  - Thoát:     engine.waiting_records() trả list Patient -> đổi thành dict
               -> storage.save(file_luu, ...).
Định dạng file CSV không đổi; việc đổi dict <-> Patient nằm ở CLI.

Chạy:  python src/cli.py [file_nạp] [file_lưu]
Mặc định nạp data/patients_10k.csv, lưu ra data/patients_saved.csv
(lưu ra file khác để không ghi đè dữ liệu benchmark).
"""
import os
import sys

# Code của mỗi thành viên nằm ở thư mục riêng trong do-an/.
# Thêm src/ của TV1 (hash_table), TV2 (heap), TV3 (engine, patient) vào đường dẫn import.
_DO_AN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
for _ten in ("Hau - 24110209", "Thinh - 24110338", "Khang - 24110238"):
    _p = os.path.join(_DO_AN, _ten, "src")
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.append(_p)

import storage  # noqa: E402
from patient import Patient   # noqa: E402  (src/patient.py của TV3)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def tu_dict(d):
    """dict đọc từ CSV -> đối tượng Patient cho Engine."""
    return Patient(d["id"], d["name"], d["urgency"], d["seq"])


def sang_dict(p):
    """Patient từ Engine -> dict để storage ghi CSV."""
    return {"id": p.id, "name": p.name, "urgency": p.urgency, "seq": p.seq}


def hien_thi(p):
    """In một bệnh nhân trên một dòng."""
    return "%s | %s | mức khẩn %d | thứ tự đến %d" % (p.id, p.name, p.urgency, p.seq)


def nhap_urgency(loi_nhac):
    """Hỏi đến khi người dùng nhập đúng số nguyên 1–5."""
    while True:
        s = input(loi_nhac).strip()
        if s in ("1", "2", "3", "4", "5"):
            return int(s)
        print("  Mức khẩn phải là số từ 1 đến 5.")


def nhap_ma(loi_nhac):
    """Hỏi đến khi người dùng nhập mã không rỗng (Engine báo lỗi nếu mã rỗng)."""
    while True:
        ma = input(loi_nhac).strip()
        if ma:
            return ma
        print("  Mã bệnh nhân không được để trống.")


def nap_du_lieu(engine, file):
    """Đọc file bằng storage rồi đưa từng bệnh nhân cho engine.
    Trả về seq lớn nhất để bệnh nhân mới nhận seq tiếp theo."""
    seq_max = 0
    bo_qua = 0
    for d in storage.load(file):
        try:
            if not engine.add(tu_dict(d)):   # add trả False nếu trùng mã
                bo_qua += 1
        except ValueError as e:              # Engine từ chối, ví dụ urgency = 9
            print("Bỏ qua %s: %s" % (d["id"], e))
        if d["seq"] > seq_max:          # chỉ ghi nhớ số đếm, không phải truy vấn
            seq_max = d["seq"]
    if bo_qua:
        print("Bỏ qua", bo_qua, "dòng trùng mã trong file.")
    return seq_max


def chay(engine, file_luu, seq_max):
    """Vòng lặp menu. Trả về khi người dùng chọn thoát."""
    while True:
        print("\n===== HÀNG ĐỢI PHÒNG KHÁM =====")
        print("1. Thêm bệnh nhân")
        print("2. Gọi ca tiếp theo")
        print("3. Tìm theo mã")
        print("4. Đổi mức khẩn")
        print("5. Rời hàng đợi")
        print("6. Xem danh sách vừa khám")
        print("0. Lưu và thoát")
        chon = input("Chọn: ").strip()

        if chon == "1":
            ma = input("  Mã bệnh nhân: ").strip()
            ten = input("  Họ tên: ").strip()
            if ma == "" or ten == "":
                print("  Mã và họ tên không được để trống.")
                continue
            urg = nhap_urgency("  Mức khẩn (1–5, 5 là khẩn nhất): ")
            p = Patient(ma, ten, urg, seq_max + 1)   # cấp seq tiếp theo
            try:
                if engine.add(p):
                    seq_max += 1
                    print("  Đã thêm:", hien_thi(p))
                else:
                    print("  Không thêm được: mã này đang có trong hàng đợi.")
            except ValueError as e:          # Engine báo dữ liệu sai
                print("  Không thêm được:", e)

        elif chon == "2":
            p = engine.call_next()
            print("  Mời bệnh nhân:", hien_thi(p) if p else "(hàng đợi trống)")

        elif chon == "3":
            p = engine.find(nhap_ma("  Mã cần tìm: "))
            print(" ", hien_thi(p) if p else "Không tìm thấy mã này.")

        elif chon == "4":
            ma = nhap_ma("  Mã bệnh nhân: ")
            urg = nhap_urgency("  Mức khẩn mới (1–5): ")
            try:
                p = engine.update_urgency(ma, urg)
                print("  Đã cập nhật:", hien_thi(p) if p else "Không tìm thấy mã này.")
            except ValueError as e:
                print("  Lỗi:", e)

        elif chon == "5":
            p = engine.leave(nhap_ma("  Mã bệnh nhân rời đi: "))
            print("  Đã rời hàng đợi:", hien_thi(p) if p else "Không tìm thấy mã này.")

        elif chon == "6":
            ds = engine.latest(10)
            if not ds:
                print("  Chưa có ai được khám.")
            for i, p in enumerate(ds, 1):
                print("  %d. %s" % (i, hien_thi(p)))

        elif chon == "0":
            try:
                storage.save(file_luu, [sang_dict(p) for p in engine.waiting_records()])
            except OSError as e:             # ví dụ file đang mở trong Excel
                print("  Không lưu được:", e)
                print("  Hãy đóng file đó rồi chọn 0 lại.")
                continue
            print("Đã lưu vào", file_luu)
            return

        else:
            print("  Lựa chọn không hợp lệ.")


def main(engine):
    file_nap = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA_DIR, "patients_10k.csv")
    file_luu = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DATA_DIR, "patients_saved.csv")
    try:
        seq_max = nap_du_lieu(engine, file_nap)
    except (OSError, ValueError) as e:       # không có file, hoặc file sai định dạng
        print("Không nạp được file:", e)
        return
    print("Đã nạp xong dữ liệu từ", file_nap)
    chay(engine, file_luu, seq_max)


def tao_engine():
    """Lắp Engine thật: HashTable (TV1), Heap (TV2), RecentBuffer (TV4), Engine (TV3)."""
    from engine import Engine
    from hash_table import HashTable
    from heap import Heap
    from recent import RecentBuffer
    return Engine(HashTable(), Heap(), RecentBuffer(10))


if __name__ == "__main__":
    main(tao_engine())
