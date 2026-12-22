"""
Test cho recent.py.  Chạy:  python -m unittest discover -s tests -v
"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from recent import RecentBuffer  # noqa: E402


class MangDem(list):
    """List có đếm số lần đọc/ghi ô, để kiểm tra chi phí mà không cần đo giờ."""
    doc = ghi = 0

    def __getitem__(self, i):
        self.doc += 1
        return super().__getitem__(i)

    def __setitem__(self, i, x):
        self.ghi += 1
        super().__setitem__(i, x)


class TestRecentBuffer(unittest.TestCase):

    def test_buffer_rong(self):
        b = RecentBuffer(10)
        self.assertEqual(b.latest(5), [])
        self.assertEqual(len(b), 0)

    def test_chua_day(self):
        # Thêm 3 người vào buffer 10 ô: lấy ra theo thứ tự mới nhất trước
        b = RecentBuffer(10)
        for x in ["A", "B", "C"]:
            b.push(x)
        self.assertEqual(b.latest(3), ["C", "B", "A"])
        self.assertEqual(b.latest(2), ["C", "B"])
        self.assertEqual(len(b), 3)

    def test_vua_day(self):
        # Thêm đúng 10 người: chưa ai bị đè, head quay về 0
        b = RecentBuffer(10)
        for i in range(1, 11):
            b.push(i)
        self.assertEqual(b.latest(10), [10, 9, 8, 7, 6, 5, 4, 3, 2, 1])
        self.assertEqual(b.head, 0)
        self.assertEqual(len(b), 10)

    def test_ghi_de_vong_2(self):
        # Thêm 13 người: 1, 2, 3 cũ nhất bị đè bởi 11, 12, 13
        b = RecentBuffer(10)
        for i in range(1, 14):
            b.push(i)
        self.assertEqual(b.latest(10), [13, 12, 11, 10, 9, 8, 7, 6, 5, 4])
        self.assertEqual(len(b), 10)          # không bao giờ vượt 10
        self.assertEqual(b.data[0], 11)       # ô 0 đã bị ghi đè

    def test_n_lon_hon_so_phan_tu(self):
        b = RecentBuffer(10)
        b.push("A")
        b.push("B")
        self.assertEqual(b.latest(100), ["B", "A"])

    def test_n_bang_0_hoac_am(self):
        b = RecentBuffer(10)
        b.push("A")
        self.assertEqual(b.latest(0), [])
        self.assertEqual(b.latest(-3), [])

    def test_luu_ca_dict_benh_nhan(self):
        # Buffer chứa được bản ghi bệnh nhân giống storage.load trả về
        b = RecentBuffer(3)
        p = {"id": "BN000001", "name": "Nguyễn Văn An", "urgency": 5, "seq": 1}
        b.push(p)
        self.assertEqual(b.latest(1), [p])

    def test_ngau_nhien_doi_chieu_list(self):
        # Đối chiếu với cách làm đơn giản chắc chắn đúng: giữ hết rồi lấy k người cuối
        rng = random.Random(42)
        for k in (1, 2, 10):
            b, tat_ca = RecentBuffer(k), []
            for x in range(200):
                b.push(x)
                tat_ca.append(x)
                n = rng.randint(0, k + 3)
                self.assertEqual(b.latest(n), tat_ca[-k:][::-1][:n])

    def test_chi_phi_push_O1_latest_On(self):
        # push luôn ghi đúng 1 ô dù buffer to hay nhỏ; latest(n) đọc đúng n ô
        for k in (10, 1000):
            b = RecentBuffer(k)
            for x in range(k):          # làm đầy trước
                b.push(x)
            b.data = MangDem(b.data)
            b.push("moi")
            self.assertEqual((b.data.ghi, b.data.doc), (1, 0))
            b.latest(5)
            self.assertEqual((b.data.ghi, b.data.doc), (1, 5))

    def test_capacity_khong_hop_le(self):
        with self.assertRaises(ValueError):
            RecentBuffer(0)


if __name__ == "__main__":
    unittest.main()
