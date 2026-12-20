"""
patient.py (bản tạm trong tests/) - chỉ để test CLI khi chưa có src/patient.py của TV3.
Khi src/patient.py thật có mặt, Python sẽ dùng bản trong src/ (vì src/ đứng trước trong sys.path).
"""


class Patient:
    def __init__(self, id, name, urgency, seq):
        self.id = id
        self.name = name
        self.urgency = urgency
        self.seq = seq
