# D2 – Tài liệu yêu cầu và bài toán (bản nháp, cần nhóm duyệt)

## 1. Lĩnh vực

**Hàng đợi và hồ sơ bệnh nhân phòng khám.** Phòng khám theo dõi bệnh nhân và lượt khám. Nhân viên cần tra hồ sơ nhanh, luôn gọi ca khẩn cấp nhất trước, cập nhật tình trạng khi bệnh nhân thay đổi, và xem những ca vừa được khám.

Hệ thống lưu số lượng hồ sơ ngày càng nhiều và phải trả lời nhanh các câu hỏi vận hành cố định, kể cả khi dữ liệu thay đổi liên tục.

## 2. Hai yêu cầu bắt buộc chung

- **MC1: tra cứu chính xác ở quy mô lớn.** Lấy đúng hồ sơ một bệnh nhân theo mã bệnh nhân, nhanh, ở quy mô mà quét từng hồ sơ một sẽ bị chậm. Trong phòng khám đây là thao tác của lễ tân và bác sĩ khi bệnh nhân đưa mã hoặc quét thẻ.
- **MC2: truy xuất theo mức ưu tiên.** Mỗi lần gọi ca tiếp theo phải lấy được ca khẩn cấp nhất; nếu nhiều ca cùng mức khẩn cấp thì ca đến trước được khám trước. Việc này lặp lại liên tục trong ngày làm việc.

## 3. Các yêu cầu do nhóm tự xác định

Cả ba yêu cầu mô tả hành vi người dùng cần, không nêu cách cài đặt.

- **TC1: cập nhật mức khẩn cấp của một bệnh nhân cụ thể.** Một bệnh nhân đang chờ có thể trở nặng hoặc đỡ hơn, khi đó nhân viên tăng hoặc giảm mức khẩn cấp của chính người đó trong khoảng 1 đến 5. Lần gọi ca tiếp theo dùng mức mới; số thứ tự đến ban đầu được giữ nguyên để phân xử khi hai ca bằng mức. Nếu mã không có trong hàng đợi thì báo không tìm thấy và giữ nguyên dữ liệu. Khác MC1 và MC2 ở chỗ phải vừa tìm đúng một người vừa thay đổi vị trí của người đó trong thứ tự ưu tiên.
- **TC2: bệnh nhân rời hàng đợi giữa chừng.** Khi bệnh nhân bỏ về hoặc hủy, người đó biến mất khỏi hàng đợi và khỏi việc tra cứu danh sách chờ, không được gọi lại từ lượt đăng ký đó, và cũng không xuất hiện trong danh sách vừa khám. Nếu mã không còn trong hàng đợi thì báo không tìm thấy và giữ nguyên dữ liệu. Khác MC1 và MC2 ở chỗ xóa một bệnh nhân bất kỳ chứ không phải người đứng đầu.
- **TC3: xem danh sách vài bệnh nhân vừa được khám gần nhất.** Nhân viên cần xem nhanh các ca vừa khám để trả lời bệnh nhân hoặc đối chiếu. Danh sách giữ đúng 10 ca, mới nhất trước; khi có ca thứ 11 thì bỏ ca cũ nhất. Trong phạm vi mô phỏng của đồ án, một ca được tính là đã khám ngay khi được gọi thành công; thao tác xác nhận hoàn tất sau khi khám xong nằm ngoài phạm vi.

## 4. Cặp yêu cầu xung đột

**MC2 (luôn lấy được ca khẩn cấp nhất ngay) và TC1 (tìm đúng một bệnh nhân theo mã rồi đặt lại vị trí theo mức khẩn cấp mới).**

- Để luôn lấy được ca khẩn cấp nhất ngay, dữ liệu phải được tổ chức theo mức khẩn cấp.
- Để cập nhật đúng một bệnh nhân theo mã, phải tìm được người đó rồi đặt lại vị trí của người đó theo mức mới, tức là dữ liệu phải được tổ chức theo mã.
- Hai cách tổ chức này khác nhau; một cách tổ chức đơn lẻ không đáp ứng tốt cả hai. Cách giải quyết do nhóm chọn sẽ được trình bày trong D3.
- TC2 cũng cần thao tác theo mã (xóa một người bất kỳ) nên chịu cùng sức ép với TC1, nhưng cặp xung đột chính của nhóm là MC2 với TC1.

## 5. Quy mô và dữ liệu

- Dữ liệu giả lập, tối thiểu 10.000 hồ sơ, đo ở ít nhất hai mốc cách nhau ít nhất một bậc độ lớn (dự kiến 10.000 và 100.000).
- Mỗi hồ sơ gồm: mã bệnh nhân, họ tên, mức khẩn cấp, số thứ tự đến.
- Thang mức khẩn cấp: số nguyên từ 1 đến 5, 5 là khẩn cấp nhất (khớp với Engine và dữ liệu mẫu của nhóm).
- Mục tiêu quy mô cần xác nhận với giảng viên trước ngày 12.

## 6. Ngoài phạm vi

Đồ thị và duyệt đồ thị, đường đi ngắn nhất, quy hoạch động, giao diện web (chỉ dùng dòng lệnh).
