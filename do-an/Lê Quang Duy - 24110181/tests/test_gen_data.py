"""
Test cho gen_data.py.  Chạy:  python -m unittest discover -s tests -v
"""
import os
import random
import sys
import unittest

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(GOC, "src"))
import gen_data  # noqa: E402
import storage  # noqa: E402


class TestGenData(unittest.TestCase):

    def test_dinh_dang_du_lieu(self):
        ds = gen_data.make_patients(1000, random.Random(1))
        self.assertEqual(ds[0]["id"], "BN000001")
        self.assertEqual(len({p["id"] for p in ds}), 1000)              # mã không trùng
        self.assertEqual([p["seq"] for p in ds], list(range(1, 1001)))  # seq tăng từ 1
        self.assertEqual({p["urgency"] for p in ds}, {1, 2, 3, 4, 5})   # đủ mức 1–5

    def test_file_csv_dung_quy_mo_va_seed(self):
        # Hai file dùng cho benchmark phải đúng 10.000 / 100.000 dòng (cách nhau 10 lần)
        # và sinh lại bằng seed 42 thì ra y hệt
        for n, ten in [(10_000, "patients_10k.csv"), (100_000, "patients_100k.csv")]:
            with self.subTest(file=ten):
                trong_file = storage.load(os.path.join(GOC, "data", ten))
                sinh_lai = gen_data.make_patients(n, random.Random(gen_data.SEED))
                self.assertEqual(len(trong_file), n)
                self.assertTrue(trong_file == sinh_lai)


if __name__ == "__main__":
    unittest.main()
