"""Bản "ngây thơ" (naive) để so sánh với Engine của nhóm.

Chỉ dùng MỘT list thường, không index, không heap, không hash:
  - find          : duyệt hết list            -> O(n)
  - call_next     : quét hết list tìm ca khẩn nhất -> O(n)
  - update_priority: find (O(n)) rồi sửa tại chỗ    -> O(n)
Quy ước khớp Engine: urgency 1-5 (5 khẩn nhất); cùng mức thì seq nhỏ (đến trước) được gọi trước.
"""


class Patient:
    __slots__ = ("id", "name", "urgency", "seq")

    def __init__(self, pid, name, urgency, seq):
        self.id, self.name, self.urgency, self.seq = pid, name, urgency, seq

    def __repr__(self):
        return f"Patient({self.id}, {self.name!r}, u={self.urgency}, seq={self.seq})"


class NaiveQueue:
    def __init__(self):
        self._items = []
        self._next_seq = 0

    def __len__(self):
        return len(self._items)

    def add(self, pid, name, urgency, seq=None):
        if not 1 <= urgency <= 5:
            raise ValueError("urgency phải trong 1..5")
        if seq is None:
            seq = self._next_seq
        self._next_seq = max(self._next_seq, seq + 1)
        # Không kiểm tra trùng id ở đây (sẽ O(n)); nạp 100k bệnh nhân sẽ quá chậm.
        self._items.append(Patient(pid, name, urgency, seq))

    def find(self, pid):
        for p in self._items:          # duyệt hết
            if p.id == pid:
                return p
        return None

    def call_next(self):
        if not self._items:
            return None
        best = self._items[0]
        for p in self._items:          # quét hết
            if p.urgency > best.urgency or (p.urgency == best.urgency and p.seq < best.seq):
                best = p
        self._items.remove(best)       # list.remove cũng O(n)
        return best

    def update_priority(self, pid, new_urgency):
        if not 1 <= new_urgency <= 5:
            raise ValueError("urgency phải trong 1..5")
        p = self.find(pid)
        if p is None:
            return False
        p.urgency = new_urgency        # giữ nguyên seq (xác nhận lại với TV3)
        return True

    def remove(self, pid):
        p = self.find(pid)
        if p is None:
            return False
        self._items.remove(p)
        return True
