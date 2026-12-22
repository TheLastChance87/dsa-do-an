from dataclasses import replace

class EngineConsistencyError(RuntimeError):
    """Các cấu trúc của Engine có thể đã mất đồng bộ. Ném ra thông báo!"""


class Engine:
    """Điều phối hàng chờ bằng ba cấu trúc:
    index: bảng băm tra bệnh nhân theo mã, trung bình O(1).
    heap: hàng đợi ưu tiên, lấy ca tiếp theo trong O(log n) kỳ vọng.
    recent: bộ đệm vòng lưu các ca vừa được gọi.
    """

    def __init__(self, index, heap, recent):
        self.index = index
        self.heap = heap
        self.recent = recent
        self._healthy = True

    def add(self, patient):
        """Thêm bệnh nhân. Trả True nếu bệnh nhân được thêm, False nếu trùng mã bệnh nhân."""
        self._check_health()
        self._check_id(patient.id)
        if not isinstance(patient.name, str) or not patient.name.strip():
            raise ValueError("Tên bệnh nhân không được để trống.")
        self._check_urgency(patient.urgency)
        if type(patient.seq) is not int or patient.seq < 1:
            raise ValueError("Thứ tự đến phải là số nguyên dương.")
        if self.index.get(patient.id) is not None:
            return False

        # Bảng băm và Heap dùng chung một bản ghi nội bộ.
        record = replace(patient)
        try:
            self.index.put(record.id, record)
            self.heap.push(record)
        except Exception:
            self._healthy = False
            raise
        return True

    def find(self, key):
        """Tra bệnh nhân đang chờ theo mã."""
        self._check_health()
        self._check_id(key)
        patient = self.index.get(key)
        return replace(patient) if patient is not None else None

    def call_next(self):
        """Gọi ca đầu Heap, xóa khỏi bảng tra cứu rồi ghi lịch sử."""
        self._check_health()
        try:
            patient = self.heap.pop()
            if patient is None:
                return None

            removed = self.index.remove(patient.id)
            if removed is not patient:
                raise EngineConsistencyError("Ca lấy từ Heap không khớp với bảng tra cứu.")
            self.recent.push(replace(patient))
            return replace(patient)
        except Exception:
            self._healthy = False
            raise

    def update_urgency(self, key, urgency):
        """Đổi mức khẩn và để Heap tự điều chỉnh vị trí."""
        self._check_health()
        self._check_id(key)
        self._check_urgency(urgency)
        patient = self.index.get(key)
        if patient is None:
            return None

        try:
            # Heap đọc mức cũ, đổi mức mới và vun lên hoặc xuống.
            updated = self.heap.update_urgency(key, urgency)
            if updated is not patient or updated.urgency != urgency:
                raise EngineConsistencyError("Heap chưa cập nhật đúng lượt chờ.")
            return replace(updated)
        except Exception:
            self._healthy = False
            raise

    def leave(self, key):
        """Hủy lượt theo mã. Chỉ ca đã gọi mới được ghi vào lịch sử."""
        self._check_health()
        self._check_id(key)
        patient = self.index.get(key)
        if patient is None:
            return None

        try:
            # Xóa khỏi Heap để lượt này không được gọi.
            if self.heap.remove(key) is not patient:
                raise EngineConsistencyError("Heap xóa sai lượt chờ.")
            # Xóa khỏi bảng băm để mã này không còn tra được.
            if self.index.remove(key) is not patient:
                raise EngineConsistencyError("Bảng tra cứu xóa sai lượt chờ.")
            return replace(patient)
        except Exception:
            self._healthy = False
            raise

    def latest(self, n=10):
        """Lấy các ca vừa được gọi, mới nhất trước."""
        self._check_health()
        if type(n) is not int or n < 0:
            raise ValueError("Số lượt cần xem phải là số nguyên không âm.")
        return [replace(patient) for patient in self.recent.latest(n)]

    def waiting_records(self):
        """Lấy các ca đang chờ để CLI lưu CSV."""
        self._check_health()
        return [replace(patient) for patient in self.index.values()]

    def _check_health(self):
        # Dừng sử dụng nếu một thao tác ghi trước đó gặp lỗi giữa chừng.
        if not self._healthy:
            raise EngineConsistencyError("Dữ liệu có thể mất đồng bộ. Cần xem và sửa lại!")

    @staticmethod
    def _check_id(key):
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Mã bệnh nhân phải là chuỗi không rỗng.")
        if key != key.strip():
            raise ValueError("Mã bệnh nhân không được có dấu cách ở đầu hoặc cuối.")

    @staticmethod
    def _check_urgency(urgency):
        if type(urgency) is not int or not 1 <= urgency <= 5:
            raise ValueError("Mức khẩn phải là số nguyên từ 1 đến 5.")
