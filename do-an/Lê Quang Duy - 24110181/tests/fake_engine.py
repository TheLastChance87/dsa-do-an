"""
fake_engine.py - Engine GIẢ, chỉ để thử CLI trong lúc chờ engine.py của TV3.

Cố ý viết kiểu "ngây thơ" bằng list (quét hết), KHÔNG phải thiết kế của nhóm.
Trả về Patient giống hợp đồng Engine của TV3 (add trả True/False,
không thấy thì None). Khi có engine.py thật thì không dùng file này nữa.

Chạy thử CLI với engine giả:  python tests/fake_engine.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from recent import RecentBuffer  # noqa: E402


class FakeEngine:
    def __init__(self):
        self.ds = []
        self.recent = RecentBuffer(10)

    def add(self, p):
        if p.urgency < 1 or p.urgency > 10:
            raise ValueError("urgency phải từ 1 đến 10")
        if self.find(p.id):
            return False
        self.ds.append(p)
        return True

    def find(self, ma):
        for p in self.ds:
            if p.id == ma:
                return p
        return None

    def call_next(self):
        if not self.ds:
            return None
        best = max(self.ds, key=lambda p: (p.urgency, -p.seq))
        self.ds.remove(best)
        self.recent.push(best)
        return best

    def update_urgency(self, ma, urg):
        p = self.find(ma)
        if p:
            p.urgency = urg
        return p

    def leave(self, ma):
        p = self.find(ma)
        if p:
            self.ds.remove(p)
        return p

    def latest(self, k):
        return self.recent.latest(k)

    def waiting_records(self):
        return list(self.ds)


if __name__ == "__main__":
    import cli  # noqa: E402
    cli.main(FakeEngine())
