# D3 – Phần MC1: tra cứu bệnh nhân theo mã (TV1)

Bản nháp, TV1 đọc lại và nhóm duyệt trước khi ghép vào D3 chung.

## 1. Bài toán và cách hệ thống được dùng

- **Vào:** mã bệnh nhân (chuỗi, duy nhất, ví dụ `BN000123`).
- **Ra:** hồ sơ của bệnh nhân đó, hoặc "không có".
- **Cách dùng thực tế:** lễ tân và bác sĩ tra đúng một mã rất thường xuyên. Hồ sơ được thêm khi bệnh nhân đến và bị xóa khi bệnh nhân được khám xong hoặc rời hàng đợi, nên tập hồ sơ thay đổi liên tục.
- **Không cần:** duyệt hồ sơ theo thứ tự mã, tra theo khoảng mã, tìm hồ sơ "lớn nhất/nhỏ nhất" theo mã. Việc lấy ca khẩn cấp nhất thuộc yêu cầu MC2, không thuộc MC1.
- **Quy mô:** từ 10.000 đến 100.000 hồ sơ.

## 2. Các lựa chọn được xét

- (a) Quét tuyến tính một danh sách hồ sơ.
- (b) Mảng sắp xếp theo mã, tìm bằng tìm kiếm nhị phân.
- (c) Bảng băm (hash table).
- Cây tìm kiếm cân bằng có độ phức tạp tra cứu tương tự (b) nhưng cập nhật tốt hơn; không chọn vì không cần thứ tự theo mã nên không đáng độ phức tạp cài đặt (xem mục 7).

## 3. Bảng so sánh theo 7 tiêu chí

| Tiêu chí | (a) Quét tuyến tính | (b) Mảng sắp xếp + nhị phân | (c) Bảng băm |
|---|---|---|---|
| 1. Tìm theo key | O(n) | O(log n) | O(1) trung bình, O(n) tệ nhất |
| 2. Tìm theo vị trí | O(1) theo chỉ số | O(1) theo chỉ số | Không hỗ trợ |
| 3. Chi phí thêm/xóa | Thêm O(1), xóa O(n) vì phải tìm | O(n) vì phải dời phần tử | O(1) trung bình |
| 4. Duyệt theo thứ tự | Không (phải sắp xếp, O(n log n)) | Có, O(n) | Không |
| 5. Truy vấn khoảng / láng giềng | Không | Có | Không |
| 6. Phần tử cực trị (nhỏ/lớn nhất theo mã) | O(n) | O(1) | O(n) |
| 7. Tệ nhất so với trung bình | Luôn O(n) | Tra cứu luôn O(log n) | Tệ nhất O(n) khi đụng độ hàng loạt |

Với MC1 chỉ các tiêu chí 1, 3 và 7 thực sự quan trọng; tiêu chí 4, 5, 6 không phải nhu cầu của yêu cầu này.

## 4. Trả lời Q1–Q4

- **Q1: Có cần thứ tự không?** Không. MC1 chỉ tra đúng một mã.
- **Q2: Loại key và workload ra sao?** Key là chuỗi mã, tra chính xác rất nhiều lần, đồng thời thêm và xóa liên tục.
- **Q3: Có chấp nhận được trường hợp tệ nhất không?** Chấp nhận. Hàm băm nhân 31 rải đều với mã dạng `BN000001`, và bảng tự tăng gấp đôi số ngăn khi đầy nên mỗi ngăn trung bình khoảng một hồ sơ. Trường hợp tệ nhất O(n) chỉ xảy ra khi rất nhiều mã rơi vào cùng một ngăn.
- **Q4: Các yếu tố phi tiệm cận?** Mỗi hồ sơ tốn thêm một con trỏ nối; thỉnh thoảng phải tăng số ngăn (rehash) tốn O(n) một lần; ở Python, hằng số của bảng băm tự cài (viết bằng Python) lớn hơn hằng số của hàm `bisect` có sẵn (viết bằng C), xem mục 5.

## 5. Kết quả đo thực tế

Cách đo: `python bench/bench_hash.py`. Mã `BN000001...`, lấy trung vị của 5 lần chạy, Python 3.10. Mỗi con số là thời gian trung bình cho một thao tác.

**Tra cứu theo mã (micro giây mỗi lần):**

| n | Bảng băm tự cài | Quét tuyến tính | Mảng sắp xếp + bisect |
|---|---|---|---|
| 10.000 | 1,83 | 203,5 | 0,74 |
| 100.000 | 2,10 | 2402,8 | 1,21 |

**Thêm rồi xóa một hồ sơ (micro giây mỗi cặp):**

| n | Bảng băm tự cài | Mảng sắp xếp |
|---|---|---|
| 10.000 | 6,66 | 2,60 |
| 100.000 | 6,85 | 12,78 |

Nhận xét:

- Khi n tăng 10 lần, bảng băm gần như không đổi (1,83 → 2,10 µs), đúng với O(1) trung bình. Quét tuyến tính tăng khoảng 12 lần (203,5 → 2402,8 µs), đúng với O(n).
- Mảng sắp xếp tra cứu **nhanh hơn** bảng băm tự cài ở cả hai quy mô. Nguyên nhân chủ yếu là `bisect` được viết bằng C còn bảng băm tự cài chạy bằng Python thuần, tức là chênh lệch đến từ hằng số chứ không từ độ phức tạp.
- Chi phí cập nhật của mảng sắp xếp tăng theo n (2,60 → 12,78 µs, gấp khoảng 5 lần) vì phải dời phần tử, còn bảng băm gần như phẳng (6,66 → 6,85 µs). Ở 100.000 hồ sơ, bảng băm cập nhật rẻ hơn khoảng 1,9 lần, và khoảng cách này còn lớn hơn khi n tăng thêm.

## 6. Quyết định và đánh đổi đã chấp nhận

Chọn bảng băm cho MC1 vì tập hồ sơ thay đổi liên tục, chi phí cập nhật phải ổn định khi quy mô tăng, và không cần thứ tự theo mã. Đánh đổi đã chấp nhận:

- Không duyệt được hồ sơ theo thứ tự mã và không tra theo khoảng mã.
- Tệ nhất O(n), được giảm bằng hàm băm tốt và tự tăng số ngăn.
- Với quy mô đang xét (đến 100.000), mảng sắp xếp vẫn tra cứu nhanh hơn trong Python; lợi thế của bảng băm nằm ở chi phí cập nhật và độ ổn định khi n lớn hơn nữa.

**Điều kiện khiến lựa chọn này không còn đúng:**

- Hệ thống cần duyệt hoặc tìm theo khoảng mã (ví dụ "các mã từ BN001000 đến BN002000").
- Mã được sinh theo kiểu khiến hàm băm đụng độ hàng loạt và nhóm không thay được hàm băm.
- Cần cam kết thời gian tệ nhất chặt chẽ (khi đó dùng cây cân bằng).
- Tập hồ sơ rất nhỏ (vài chục bản ghi), khi đó quét tuyến tính đơn giản hơn và đủ nhanh.
- Tập hồ sơ gần như không đổi sau khi nạp: mảng sắp xếp lúc đó tra cứu nhanh và dùng ít bộ nhớ hơn.

## 7. Phương án bị loại

- **Quét tuyến tính:** ở 100.000 hồ sơ mỗi lần tra tốn khoảng 2,4 ms, chậm hơn bảng băm hơn 1000 lần.
- **Mảng sắp xếp + nhị phân:** tra cứu tốt nhưng mỗi lần thêm hoặc xóa phải dời phần tử, chi phí tăng theo n; tập hồ sơ của hàng đợi thay đổi liên tục.
- **Cây tìm kiếm cân bằng:** tra cứu và cập nhật đều O(log n) nhưng ta không cần thứ tự theo mã, nên không đáng độ phức tạp.
