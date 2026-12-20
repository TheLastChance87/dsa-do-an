import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hash_table import HashTable  # noqa: E402


class Item:
    """Đối tượng giả để kiểm tra get trả đúng chính đối tượng đã lưu."""

    def __init__(self, name):
        self.name = name


class TestHashTable(unittest.TestCase):
    def test_put_va_get(self):
        h = HashTable()
        h.put("BN001", 5)
        self.assertEqual(h.get("BN001"), 5)
        self.assertEqual(len(h), 1)

    def test_put_trung_key_thi_ghi_de(self):
        h = HashTable()
        h.put("BN001", 5)
        h.put("BN001", 9)
        self.assertEqual(h.get("BN001"), 9)
        self.assertEqual(len(h), 1)

    def test_get_khong_co_tra_none(self):
        h = HashTable()
        self.assertIsNone(h.get("KHONGCO"))

    def test_get_tra_dung_doi_tuong_da_luu(self):
        h = HashTable()
        a = Item("a")
        h.put("BN001", a)
        self.assertIs(h.get("BN001"), a)

    def test_remove_tra_gia_tri_vua_xoa(self):
        h = HashTable()
        a = Item("a")
        h.put("BN001", a)
        self.assertIs(h.remove("BN001"), a)
        self.assertIsNone(h.get("BN001"))
        self.assertEqual(len(h), 0)

    def test_remove_khong_co_tra_none(self):
        h = HashTable()
        self.assertIsNone(h.remove("KHONGCO"))
        h.put("BN001", 1)
        h.remove("BN001")
        self.assertIsNone(h.remove("BN001"))  # xóa lần 2

    def test_luu_duoc_so_0(self):
        # 0 là giá trị hợp lệ (vị trí 0 trong heap), không được nhầm với "không có"
        h = HashTable()
        h.put("BN001", 0)
        self.assertEqual(h.get("BN001"), 0)
        self.assertIn("BN001", h)
        self.assertEqual(h.remove("BN001"), 0)

    def test_contains(self):
        h = HashTable()
        h.put("BN001", 1)
        self.assertIn("BN001", h)
        self.assertNotIn("BN002", h)

    def test_dung_do_hai_key_cung_ngan(self):
        h = HashTable(16)
        by_index = {}
        a = b = None
        for i in range(100):  # 17 key trở lên chắc chắn có 2 key cùng ngăn
            k = "k" + str(i)
            idx = h._index(k)
            if idx in by_index:
                a, b = by_index[idx], k
                break
            by_index[idx] = k
        self.assertIsNotNone(a)
        h.put(a, 1)
        h.put(b, 2)
        self.assertEqual(h.get(a), 1)
        self.assertEqual(h.get(b), 2)
        self.assertEqual(h.remove(a), 1)  # xóa key đứng đầu hoặc cuối ngăn đều đúng
        self.assertEqual(h.get(b), 2)
        self.assertIsNone(h.get(a))

    def test_values(self):
        h = HashTable()
        for i in range(10):
            h.put("BN" + str(i), i)
        h.remove("BN3")
        self.assertEqual(sorted(h.values()), [0, 1, 2, 4, 5, 6, 7, 8, 9])

    def test_values_la_ban_sao(self):
        # Engine có thể sửa bảng trong lúc duyệt values() mà không bị lỗi
        h = HashTable()
        for i in range(5):
            h.put("BN" + str(i), i)
        for v in h.values():
            h.remove("BN" + str(v))
        self.assertEqual(len(h), 0)

    def test_nhieu_phan_tu_va_rehash(self):
        h = HashTable(2)  # bắt đầu rất nhỏ để rehash nhiều lần
        n = 20000
        for i in range(n):
            h.put("BN" + str(i), i)
        self.assertEqual(len(h), n)
        for i in range(n):
            self.assertEqual(h.get("BN" + str(i)), i)

    def test_xoa_mot_nua_roi_kiem_tra_phan_con_lai(self):
        h = HashTable()
        n = 5000
        for i in range(n):
            h.put("BN" + str(i), i)
        for i in range(0, n, 2):
            self.assertEqual(h.remove("BN" + str(i)), i)
        self.assertEqual(len(h), n // 2)
        for i in range(n):
            if i % 2 == 0:
                self.assertIsNone(h.get("BN" + str(i)))
            else:
                self.assertEqual(h.get("BN" + str(i)), i)

    def test_key_khong_phai_chuoi(self):
        h = HashTable()
        with self.assertRaises(TypeError):
            h.put(123, "x")
        with self.assertRaises(TypeError):
            h.get(None)

    def test_capacity_khong_hop_le(self):
        with self.assertRaises(ValueError):
            HashTable(0)


if __name__ == "__main__":
    unittest.main()
