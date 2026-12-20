"""
gen_data.py - Sinh dữ liệu bệnh nhân giả lập cho benchmark.

Chạy:  python src/gen_data.py
Kết quả: data/patients_10k.csv và data/patients_100k.csv

Dùng random.seed cố định nên chạy lại bao nhiêu lần cũng ra đúng file đó
(cả nhóm có cùng dữ liệu, benchmark so sánh được với nhau).
"""
import os
import random

from storage import save

SEED = 42  # hạt giống ngẫu nhiên cố định

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng"]
DEM = ["Văn", "Thị", "Minh", "Ngọc", "Quốc", "Thanh", "Hữu", "Gia"]
TEN = ["An", "Bình", "Chi", "Dũng", "Hà", "Hùng", "Lan", "Long", "Mai", "Nam",
       "Phúc", "Quân", "Sơn", "Tâm", "Thảo", "Trang", "Tuấn", "Việt", "Vy", "Yến"]


def make_patients(n, rng):
    """Tạo n bệnh nhân. id duy nhất, seq tăng dần theo thứ tự đến."""
    patients = []
    for i in range(1, n + 1):
        patients.append({
            "id": "BN%06d" % i,                     # BN000001, BN000002, ...
            "name": rng.choice(HO) + " " + rng.choice(DEM) + " " + rng.choice(TEN),
            "urgency": rng.randint(1, 10),          # 1 = nhẹ nhất, 10 = khẩn nhất
            "seq": i,                               # thứ tự đến, tăng dần
        })
    return patients


def main():
    # Thư mục data/ nằm cạnh thư mục src/
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    os.makedirs(data_dir, exist_ok=True)
    for n, name in [(10_000, "patients_10k.csv"), (100_000, "patients_100k.csv")]:
        rng = random.Random(SEED)  # mỗi file một bộ sinh riêng, cùng seed
        path = os.path.join(data_dir, name)
        save(path, make_patients(n, rng))
        print("Đã ghi", n, "bệnh nhân vào", path)


if __name__ == "__main__":
    main()
