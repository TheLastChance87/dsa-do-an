"""Binary Max-Heap tự cài (TV2) kèm map vị trí id -> chỉ số dùng HashTable (TV1).

Quy tắc ưu tiên (đã chốt toàn nhóm):
    - urgency lớn hơn được ưu tiên trước (thang nguyên 1..5, 5 là khẩn cấp nhất).
    - cùng urgency thì seq nhỏ hơn (đến trước) được ưu tiên trước.

Giao diện khớp với HeapPort trong Engine (TV3) và cli.py (TV4):
    push(patient)                 -> None
    pop()                         -> Patient | None
    remove(key)                   -> Patient | None
    update_urgency(key, urgency)  -> Patient | None

Các hàm tiện ích bổ sung:
    peek()                        -> Patient | None
    len(heap), key in heap
    check_invariants()            -> kiểm tra toàn bộ bất biến (chỉ dùng cho test/debug)
"""

import importlib.util
from pathlib import Path
from typing import Optional


def _load_hash_table_class():
    """Tải lớp HashTable của TV1 từ sys.path hoặc thư mục TV1 trong repo."""
    try:
        from hash_table import HashTable

        return HashTable
    except ImportError:
        tv1_hash = (
            Path(__file__).resolve().parents[2]
            / "Hau - 24110209"
            / "src"
            / "hash_table.py"
        )
        if not tv1_hash.is_file():
            raise ImportError(
                "Không tìm thấy hash_table.py (TV1). "
                "Hãy thêm thư mục src của TV1 vào sys.path hoặc truyền pos_map vào Heap(pos_map=...)."
            )
        spec = importlib.util.spec_from_file_location("hash_table", tv1_hash)
        if spec is None or spec.loader is None:
            raise ImportError(f"Không thể nạp module từ {tv1_hash}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.HashTable


class Heap:
    """Binary max-heap tự cài theo (urgency giảm dần, seq tăng dần) với position map."""

    def __init__(self, pos_map=None):
        self._data = []
        if pos_map is not None:
            self._pos = pos_map
        else:
            hash_cls = _load_hash_table_class()
            self._pos = hash_cls()

    # ---- quy tắc so sánh và thao tác nội bộ -------------------------
    @staticmethod
    def _higher(a, b) -> bool:
        """Trả về True nếu bệnh nhân a có mức ưu tiên cao hơn b."""
        if a.urgency != b.urgency:
            return a.urgency > b.urgency
        return a.seq < b.seq

    @staticmethod
    def _validate_urgency(urgency: int) -> None:
        if type(urgency) is not int or not 1 <= urgency <= 5:
            raise ValueError("urgency must be an integer from 1 to 5")

    def _swap(self, i: int, j: int) -> None:
        if i == j:
            return
        data = self._data
        data[i], data[j] = data[j], data[i]
        self._pos.put(data[i].id, i)
        self._pos.put(data[j].id, j)

    def _sift_up(self, idx: int) -> int:
        data = self._data
        while idx > 0:
            parent = (idx - 1) // 2
            if self._higher(data[idx], data[parent]):
                self._swap(idx, parent)
                idx = parent
            else:
                break
        return idx

    def _sift_down(self, idx: int) -> int:
        data = self._data
        n = len(data)
        while True:
            left = 2 * idx + 1
            if left >= n:
                break
            best = left
            right = left + 1
            if right < n and self._higher(data[right], data[left]):
                best = right
            if self._higher(data[best], data[idx]):
                self._swap(idx, best)
                idx = best
            else:
                break
        return idx

    # ---- giao diện chính (HeapPort) ---------------------------------
    def push(self, patient) -> None:
        """Thêm đối tượng Patient vào heap (giữ nguyên tham chiếu đối tượng)."""
        if self._pos.get(patient.id) is not None:
            raise ValueError(f"Duplicate patient id in heap: {patient.id}")
        idx = len(self._data)
        self._data.append(patient)
        self._pos.put(patient.id, idx)
        self._sift_up(idx)

    def pop(self) -> Optional[object]:
        """Lấy và xóa bệnh nhân ưu tiên cao nhất, hoặc None nếu heap rỗng."""
        if not self._data:
            return None
        top = self._data[0]
        last = self._data.pop()
        self._pos.remove(top.id)
        if self._data:
            self._data[0] = last
            self._pos.put(last.id, 0)
            self._sift_down(0)
        return top

    def remove(self, key: str) -> Optional[object]:
        """Xóa và trả về bệnh nhân theo mã trong O(log n), hoặc None nếu không có."""
        idx = self._pos.get(key)
        if idx is None:
            return None
        target = self._data[idx]
        last = self._data.pop()
        self._pos.remove(key)
        if idx < len(self._data):
            self._data[idx] = last
            self._pos.put(last.id, idx)
            if idx > 0 and self._higher(self._data[idx], self._data[(idx - 1) // 2]):
                self._sift_up(idx)
            else:
                self._sift_down(idx)
        return target

    def update_urgency(self, key: str, urgency: int) -> Optional[object]:
        """Cập nhật mức khẩn cấp tại chỗ (giữ nguyên seq), sift lại và trả đối tượng."""
        self._validate_urgency(urgency)
        idx = self._pos.get(key)
        if idx is None:
            return None
        patient = self._data[idx]
        old_urgency = patient.urgency
        if urgency == old_urgency:
            return patient
        patient.urgency = urgency
        if urgency > old_urgency:
            self._sift_up(idx)
        else:
            self._sift_down(idx)
        return patient

    # ---- hàm tiện ích & kiểm tra bất biến (test/debug) --------------
    def peek(self) -> Optional[object]:
        """Xem bệnh nhân đứng đầu mà không xóa (O(1)), hoặc None nếu rỗng."""
        return self._data[0] if self._data else None

    def __len__(self) -> int:
        return len(self._data)

    def __contains__(self, key: str) -> bool:
        return self._pos.get(key) is not None

    def check_invariants(self) -> None:
        """Kiểm tra heap property và đồng bộ position map (chỉ gọi trong test)."""
        n = len(self._data)
        if len(self._pos) != n:
            raise AssertionError(
                f"pos_map size ({len(self._pos)}) != heap size ({n})"
            )
        for i, patient in enumerate(self._data):
            mapped = self._pos.get(patient.id)
            if mapped != i:
                raise AssertionError(
                    f"pos_map[{patient.id!r}] == {mapped!r}, expected {i}"
                )
            if i > 0:
                parent = (i - 1) // 2
                if self._higher(patient, self._data[parent]):
                    raise AssertionError(
                        f"Heap property violated at index {i} ({patient}) "
                        f"over parent {parent} ({self._data[parent]})"
                    )
