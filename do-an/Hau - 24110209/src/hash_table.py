"""Hash table tự cài (TV1): mỗi ngăn (bucket) là một danh sách liên kết đơn.

Giao diện khớp với phần Hash mà Engine cần:
    put(key, value)  -> None   (trùng key thì ghi đè)
    get(key)         -> value, hoặc None nếu không có
    remove(key)      -> value vừa xóa, hoặc None nếu không có
    values()         -> list các value đang lưu (không có thứ tự)

Key phải là chuỗi. Value là gì cũng được (Patient, số nguyên, ...).
"""


class _Node:
    """Một phần tử trong danh sách của một ngăn."""

    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, next_node):
        self.key = key
        self.value = value
        self.next = next_node


class HashTable:
    def __init__(self, capacity=16):
        if capacity < 1:
            raise ValueError("capacity phải >= 1")
        self._capacity = capacity
        self._buckets = [None] * capacity  # None nghĩa là ngăn rỗng
        self._size = 0

    # ---- hàm băm ----------------------------------------------------
    def _hash(self, key):
        if not isinstance(key, str):
            raise TypeError("key phải là chuỗi")
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % 1000000007
        return h

    def _index(self, key):
        return self._hash(key) % self._capacity

    def _find(self, key):
        """Trả về node chứa key, hoặc None nếu không có."""
        node = self._buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return node
            node = node.next
        return None

    # ---- tăng kích thước --------------------------------------------
    def _rehash(self, new_capacity):
        new_buckets = [None] * new_capacity
        for head in self._buckets:
            node = head
            while node is not None:
                next_node = node.next
                idx = self._hash(node.key) % new_capacity
                node.next = new_buckets[idx]
                new_buckets[idx] = node
                node = next_node
        self._buckets = new_buckets
        self._capacity = new_capacity

    # ---- giao diện chính --------------------------------------------
    def put(self, key, value):
        node = self._find(key)
        if node is not None:  # đã có key -> ghi đè
            node.value = value
            return
        if self._size + 1 > self._capacity:  # đầy thì tăng gấp đôi số ngăn
            self._rehash(self._capacity * 2)
        idx = self._index(key)
        self._buckets[idx] = _Node(key, value, self._buckets[idx])
        self._size += 1

    def get(self, key):
        node = self._find(key)
        return None if node is None else node.value

    def remove(self, key):
        idx = self._index(key)
        prev = None
        node = self._buckets[idx]
        while node is not None:
            if node.key == key:
                if prev is None:
                    self._buckets[idx] = node.next
                else:
                    prev.next = node.next
                self._size -= 1
                return node.value
            prev = node
            node = node.next
        return None

    def values(self):
        result = []
        for head in self._buckets:
            node = head
            while node is not None:
                result.append(node.value)
                node = node.next
        return result

    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self._find(key) is not None
