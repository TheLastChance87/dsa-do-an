"""
Test cho storage.py.  Chạy:  python -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

# Cho phép import storage từ thư mục src/
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import storage  # noqa: E402


class TestStorage(unittest.TestCase):

    def setUp(self):
        # Thư mục tạm, tự xóa sau mỗi test
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "test.csv")

    def tearDown(self):
        self.tmp.cleanup()

    def write_text(self, text):
        with open(self.path, "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def test_save_roi_load_khong_doi(self):
        # Ghi ra rồi đọc lại phải được đúng dữ liệu ban đầu (kể cả tên có dấu)
        data = [
            {"id": "BN000001", "name": "Nguyễn Văn An", "urgency": 3, "seq": 1},
            {"id": "BN000002", "name": "Trần Thị Bình", "urgency": 5, "seq": 2},
        ]
        storage.save(self.path, data)
        self.assertEqual(storage.load(self.path), data)

    def test_load_roi_save_file_giong_het(self):
        # Đọc file rồi ghi lại thì nội dung file không đổi
        text = "id,name,urgency,seq\r\nBN000001,Lê Minh Chi,2,1\r\n"
        self.write_text(text)
        storage.save(self.path, storage.load(self.path))
        with open(self.path, encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), text)

    def test_file_rong_hoan_toan(self):
        self.write_text("")
        self.assertEqual(storage.load(self.path), [])

    def test_file_chi_co_tieu_de(self):
        self.write_text("id,name,urgency,seq\n")
        self.assertEqual(storage.load(self.path), [])

    def test_save_danh_sach_rong(self):
        storage.save(self.path, [])
        self.assertEqual(storage.load(self.path), [])

    def test_file_thieu_cot(self):
        # Thiếu cột urgency -> phải báo lỗi ValueError
        self.write_text("id,name,seq\nBN000001,An,1\n")
        with self.assertRaises(ValueError):
            storage.load(self.path)

    def test_cat_dau_cach_o_ma(self):
        # File nhập tay hay dư dấu cách quanh mã bệnh nhân
        self.write_text("id,name,urgency,seq\n BN000001 ,An,3,1\n")
        self.assertEqual(storage.load(self.path)[0]["id"], "BN000001")

    def test_khong_sap_xep(self):
        # storage giữ nguyên thứ tự dòng trong file, không tự sắp xếp
        data = [
            {"id": "BN000002", "name": "B", "urgency": 1, "seq": 2},
            {"id": "BN000001", "name": "A", "urgency": 5, "seq": 1},
        ]
        storage.save(self.path, data)
        self.assertEqual([p["id"] for p in storage.load(self.path)], ["BN000002", "BN000001"])


if __name__ == "__main__":
    unittest.main()
