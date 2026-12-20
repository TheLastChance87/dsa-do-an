# D2 – Tài liệu yêu cầu và bài toán (bản nháp, cần nhóm duyệt)

## 1. Lĩnh vực

**Hàng đợi và hồ sơ bệnh nhân phòng khám.** Phòng khám theo dõi bệnh nhân và lượt khám. Nhân viên cần tra hồ sơ nhanh, luôn gọi ca khẩn cấp nhất trước, cập nhật tình trạng khi bệnh nhân thay đổi, và xem những ca vừa được khám.

Hệ thống lưu số lượng hồ sơ ngày càng nhiều và phải trả lời nhanh các câu hỏi vận hành cố định, kể cả khi dữ liệu thay đổi liên tục.

## 2. Hai yêu cầu bắt buộc chung

- **MC1: tra cứu chính xác ở quy mô lớn.** Lấy đúng hồ sơ một bệnh nhân theo mã bệnh nhân, nhanh, ở quy mô mà quét từng hồ sơ một sẽ bị chậm. Trong phòng khám đây là thao tác của lễ tân và bác sĩ khi bệnh nhân đưa mã hoặc quét thẻ.
- **MC2: truy xuất theo mức ưu tiên.** Mỗi lần gọi ca tiếp theo phải lấy được ca khẩn cấp nhất; nếu nhiều ca cùng mức khẩn cấp thì ca đến trước được khám trước. Việc này lặp lại liên tục trong ngày làm việc.

## 3. Các yêu cầu do nhóm tự xác định

Cả ba yêu cầu mô tả hành vi người dùng cần, không nêu cách cài đặt.

- **TC1: cập nhật mức khẩn cấp của một bệnh nhân cụ thể.** Một bệnh nhân đang chờ có thể trở nặng, khi đó nhân viên đổi mức khẩn cấp của chính người đó và thứ tự gọi phải thay đổi theo ngay. Khác MC1 và MC2 ở chỗ phải vừa tìm đúng một người vừa thay đổi vị trí của người đó trong thứ tự ưu tiên.
- **TC2: bệnh nhân rời hàng đợi giữa chừng.** Bệnh nhân bỏ về hoặc hủy, nhân viên xóa đúng người đó khỏi hàng đợi, và người đó không được gọi nhầm sau đó. Khác MC1 và MC2 ở chỗ xóa một bệnh nhân bất kỳ chứ không phải người đứng đầu.
- **TC3: xem danh sách vài bệnh nhân vừa được khám gần nhất.** Nhân viên cần xem nhanh các ca vừa khám (ví dụ 10 ca gần nhất, mới nhất trước) để trả lời bệnh nhân hoặc đối chiếu. Danh sách luôn được cập nhật khi có ca mới được khám và chỉ giữ một số lượng cố định.

## 4. Cặp yêu cầu xung đột

**MC2 (luôn lấy được ca khẩn cấp nhất ngay) và TC1/TC2 (tìm đúng một bệnh nhân theo mã rồi sửa hoặc xóa).**

- Để luôn lấy được ca khẩn cấp nhất ngay, dữ liệu phải được tổ chức theo mức khẩn cấp.
- Để tìm đúng một bệnh nhân theo mã rồi sửa hoặc xóa, dữ liệu phải được tổ chức theo mã.
- Hai cách tổ chức này khác nhau; một cách tổ chức đơn lẻ không đáp ứng tốt cả hai. Cách giải quyết do nhóm chọn sẽ được trình bày trong D3.

## 5. Quy mô và dữ liệu

- Dữ liệu giả lập, tối thiểu 10.000 hồ sơ, đo ở ít nhất hai mốc cách nhau ít nhất một bậc độ lớn (dự kiến 10.000 và 100.000).
- Mỗi hồ sơ gồm: mã bệnh nhân, họ tên, mức khẩn cấp, số thứ tự đến.
- Thang mức khẩn cấp: số nguyên từ 1 đến 5, 5 là khẩn cấp nhất (khớp với Engine và dữ liệu mẫu của nhóm).
- Mục tiêu quy mô cần xác nhận với giảng viên trước ngày 12.

## 6. Ngoài phạm vi

Đồ thị và duyệt đồ thị, đường đi ngắn nhất, quy hoạch động, giao diện web (chỉ dùng dòng lệnh).
