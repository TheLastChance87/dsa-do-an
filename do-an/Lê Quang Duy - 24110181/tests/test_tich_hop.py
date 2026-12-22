"""
Test menu CLI với Engine THẬT (TV1 + TV2 + TV3 + TV4), không dùng engine giả.
Cần chạy trong repo nhóm, vì cli.py lấy code của các bạn ở thư mục bên cạnh.
Chạy:  python -m unittest discover -s tests -v
"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import cli  # noqa: E402
import storage  # noqa: E402


class TestCLIVoiEngineThat(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.nap = os.path.join(self.tmp.name, "in.csv")
        self.luu = os.path.join(self.tmp.name, "out.csv")

    def tearDown(self):
        self.tmp.cleanup()

    def chay(self, ds, lenh):
        """Ghi ds ra CSV, nạp vào Engine thật rồi chạy menu với các lệnh gõ sẵn."""
        storage.save(self.nap, [dict(zip(storage.COLUMNS, d)) for d in ds])
        engine, out = cli.tao_engine(), io.StringIO()
        with patch("builtins.input", side_effect=lenh), redirect_stdout(out):
            cli.chay(engine, self.luu, cli.nap_du_lieu(engine, self.nap))
        return engine, out.getvalue()

    def test_mot_phien_day_du(self):
        ds = [("A", "An", 2, 1), ("B", "Bình", 5, 2), ("C", "Chi", 5, 3), ("D", "Dũng", 1, 4)]
        lenh = ["1", "E", "Em", "3",    # thêm E, nhận seq 5
                "4", "D", "5",          # D lên mức 5, vẫn sau B, C vì đến sau
                "5", "C",               # C rời hàng đợi, không được khám
                "2", "2",               # gọi B rồi D
                "3", "A",               # A vẫn đang chờ
                "6", "0"]
        engine, out = self.chay(ds, lenh)
        self.assertLess(out.index("Mời bệnh nhân: B"), out.index("Mời bệnh nhân: D"))
        self.assertIn("A | An | mức khẩn 2", out)
        # C rời đi nên không có trong danh sách vừa khám (TC3)
        self.assertEqual([p.id for p in engine.latest(10)], ["D", "B"])
        con_lai = {p["id"]: p["seq"] for p in storage.load(self.luu)}
        self.assertEqual(con_lai, {"A": 1, "E": 5})

    def test_goi_13_ca_chi_giu_10_ca_moi_nhat(self):
        ds = [("P%02d" % i, "Ten", 3, i) for i in range(1, 14)]
        engine, _ = self.chay(ds, ["2"] * 13 + ["2", "0"])   # lần 14: hàng đợi trống
        self.assertEqual([p.id for p in engine.latest(10)],
                         ["P%02d" % i for i in range(13, 3, -1)])
        self.assertEqual(storage.load(self.luu), [])

    def test_luu_roi_nap_lai_giu_thu_tu_goi(self):
        ds = [("A", "An", 3, 1), ("B", "Bình", 5, 2), ("C", "Chi", 3, 3), ("D", "Dũng", 3, 4)]
        self.chay(ds, ["2", "0"])                            # gọi B rồi lưu
        engine = cli.tao_engine()
        cli.nap_du_lieu(engine, self.luu)
        self.assertEqual([engine.call_next().id for _ in range(3)], ["A", "C", "D"])


if __name__ == "__main__":
    unittest.main()
