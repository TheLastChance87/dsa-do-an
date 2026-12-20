"""
recent.py - Danh sách "vừa được khám" (TC3), tự cài đặt circular buffer.

Ý tưởng: một mảng cố định `capacity` ô, dùng như một vòng tròn.
- `head` là ô sẽ ghi lần tới. Ghi xong thì head tiến 1 bước,
  đến cuối mảng thì quay về ô 0 (phép chia lấy dư % capacity).
- Khi mảng đã đầy, lần ghi mới đè lên phần tử CŨ NHẤT.
- `count` là số phần tử đang có (không vượt quá capacity).

push: O(1).  latest(n): O(n).  Bộ nhớ: luôn đúng capacity ô.
"""


class RecentBuffer:

    def __init__(self, capacity=10):
        if capacity <= 0:
            raise ValueError("capacity phải lớn hơn 0")
        self.capacity = capacity
        self.data = [None] * capacity  # mảng cố định, cấp phát một lần
        self.head = 0                  # vị trí sẽ ghi lần tới
        self.count = 0                 # số phần tử đang có

    def push(self, item):
        """Thêm một bệnh nhân vừa khám. Đầy rồi thì đè lên người cũ nhất."""
        self.data[self.head] = item
        self.head = (self.head + 1) % self.capacity   # tiến 1 bước, quay vòng
        if self.count < self.capacity:
            self.count += 1

    def latest(self, n):
        """Trả về tối đa n phần tử mới nhất, người MỚI NHẤT đứng đầu."""
        k = min(n, self.count)        # không lấy quá số đang có
        result = []
        for i in range(k):
            # Phần tử mới nhất nằm ngay trước head, lùi dần i bước.
            # Trong Python, (-1) % 10 = 9 nên lùi qua ô 0 sẽ quay về cuối mảng.
            idx = (self.head - 1 - i) % self.capacity
            result.append(self.data[idx])
        return result

    def __len__(self):
        return self.count
