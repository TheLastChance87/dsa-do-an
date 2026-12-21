"""
Test cho cli.py, dùng engine giả và giả lập bàn phím.
Chạy:  python -m unittest discover -s tests -v
"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
import cli  # noqa: E402
import storage  # noqa: E402
from fake_engine import FakeEngine  # noqa: E402


def chay_voi(lenh, engine, file_luu, seq_max=0):
    """Chạy menu với danh sách lệnh gõ sẵn, trả về chữ in ra màn hình."""
    out = io.StringIO()
    with patch("builtins.input", side_effect=lenh), redirect_stdout(out):
        cli.chay(engine, file_luu, seq_max)
    return out.getvalue()


class TestCLI(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.nap = os.path.join(self.tmp.name, "in.csv")
        self.luu = os.path.join(self.tmp.name, "out.csv")
        storage.save(self.nap, [
            {"id": "BN000001", "name": "An", "urgency": 2, "seq": 1},
            {"id": "BN000002", "name": "Bình", "urgency": 5, "seq": 2},
        ])
        self.engine = FakeEngine()
        self.seq = cli.nap_du_lieu(self.engine, self.nap)

    def tearDown(self):
        self.tmp.cleanup()

    def test_nap_du_lieu(self):
        self.assertEqual(self.seq, 2)
        self.assertIsNotNone(self.engine.find("BN000002"))

    def test_goi_ca_va_xem_vua_kham(self):
        out = chay_voi(["2", "6", "0"], self.engine, self.luu, self.seq)
        self.assertIn("Mời bệnh nhân: BN000002", out)
        self.assertIn("1. BN000002", out)

    def test_them_moi_nhan_seq_tiep_theo(self):
        chay_voi(["1", "BN000003", "Chi", "4", "0"], self.engine, self.luu, self.seq)
        self.assertEqual(self.engine.find("BN000003").seq, 3)

    def test_them_trung_ma(self):
        out = chay_voi(["1", "BN000001", "X", "3", "0"], self.engine, self.luu, self.seq)
        self.assertIn("Không thêm được", out)

    def test_urgency_sai_thi_hoi_lai(self):
        out = chay_voi(["4", "BN000001", "9", "abc", "3", "0"], self.engine, self.luu, self.seq)
        self.assertIn("phải là số từ 1 đến 5", out)
        self.assertEqual(self.engine.find("BN000001").urgency, 3)

    def test_ma_khong_ton_tai(self):
        out = chay_voi(["3", "BN999999", "5", "BN999999", "0"], self.engine, self.luu, self.seq)
        self.assertEqual(out.count("Không tìm thấy mã này."), 2)

    def test_ma_rong_thi_hoi_lai(self):
        out = chay_voi(["3", "", "BN000001", "5", "", "BN000001", "0"],
                       self.engine, self.luu, self.seq)
        self.assertEqual(out.count("Mã bệnh nhân không được để trống."), 2)
        self.assertIsNone(self.engine.find("BN000001"))

    def test_hang_doi_trong(self):
        out = chay_voi(["2", "2", "2", "0"], self.engine, self.luu, self.seq)
        self.assertIn("(hàng đợi trống)", out)

    def test_luu_khi_thoat(self):
        chay_voi(["5", "BN000001", "0"], self.engine, self.luu, self.seq)
        self.assertEqual([p["id"] for p in storage.load(self.luu)], ["BN000002"])

    def test_file_trung_ma_bi_bo_qua(self):
        storage.save(self.nap, [
            {"id": "BN000001", "name": "An", "urgency": 2, "seq": 1},
            {"id": "BN000001", "name": "An", "urgency": 2, "seq": 2},
        ])
        e = FakeEngine()
        out = io.StringIO()
        with redirect_stdout(out):
            cli.nap_du_lieu(e, self.nap)
        self.assertIn("Bỏ qua 1", out.getvalue())

    def test_lua_chon_sai(self):
        out = chay_voi(["x", "0"], self.engine, self.luu, self.seq)
        self.assertIn("Lựa chọn không hợp lệ", out)


if __name__ == "__main__":
    unittest.main()
