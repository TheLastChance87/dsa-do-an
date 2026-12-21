# D3 — Phần biện minh thiết kế của TV3

**Đồ án:** Hệ thống quản lý hàng đợi và hồ sơ bệnh nhân phòng khám  
**Phạm vi:** TC2, xung đột yêu cầu, phối hợp cấu trúc, phương án bị loại và kiến trúc 3 tầng  
**Trạng thái:** Bản nháp để cá nhân kiểm chứng, chỉnh sửa và trao đổi nhóm; chưa phải báo cáo đã duyệt.  
**Người phụ trách:** TV3 — [điền họ tên sau khi tự rà soát]

## 1. Mô hình hóa TC2 — Bệnh nhân rời hàng đợi

Trong lúc chờ khám, bệnh nhân có thể hủy lượt khám. Nhân viên cần loại bỏ đúng bản ghi đang chờ theo mã bệnh nhân để người này không xuất hiện trong kết quả gọi ca tiếp theo. Thao tác này khác MC1: MC1 chỉ tra cứu và không thay đổi dữ liệu; TC2 thay đổi tập bản ghi và có thể ảnh hưởng đến thứ tự phục vụ.

- **Input:** mã định danh duy nhất của bệnh nhân đang chờ (id).
- **Output:** bản ghi đã bị loại hoặc thông báo không tồn tại; hợp đồng dự kiến trả `Optional[Patient]` (`None` nếu không có).
- **Tiền điều kiện:** id hợp lệ; hệ thống ở trạng thái nhất quán trước thao tác.
- **Hậu điều kiện thành công:** id không còn trong tập chờ; mọi bệnh nhân khác được giữ nguyên id, name, urgency, seq; quy tắc ưu tiên vẫn đúng; không thêm bệnh nhân hủy khám vào danh sách vừa khám.
- **Trường hợp đặc biệt:** id không tồn tại, hàng đợi rỗng, xóa ca khẩn cấp nhất, xóa ca không phải ưu tiên nhất, xóa ca cuối cùng, nhiều ca cùng urgency, xóa hai lần liên tiếp.

Workload dự kiến: nhiều lượt thêm, gọi ca, tra cứu, đổi mức khẩn và rời hàng đợi xen kẽ; quy mô giả lập 10.000 và 100.000 bản ghi theo kế hoạch nhóm. Tần suất cụ thể chưa có trong D2 được cung cấp; không giả định số liệu thực tế. Dominant operation của TC2 là xác định và xóa đúng bệnh nhân theo id trong tập đang chờ, đồng thời giữ khả năng gọi ca theo mức ưu tiên.

## 2. Xung đột cần giải quyết (Mục 5.4)

Cặp đề xuất: **TC2 (xóa theo id) và MC2 (liên tục lấy ca có ưu tiên cao nhất)**. MC1 (tra cứu theo id) củng cố nhu cầu chỉ mục theo id. Hai tiêu chí truy cập khác nhau: id định danh bệnh nhân, còn thứ tự ưu tiên phụ thuộc cặp (urgency, seq). Từ id đơn lẻ không suy ra được khóa ưu tiên; urgency cũng có thể thay đổi trong thời gian chờ.

Nếu chỉ tổ chức bản ghi theo id, có thể định vị bệnh nhân nhanh nhưng chưa biết ai khẩn cấp nhất mà không quét thêm. Nếu chỉ tổ chức theo ưu tiên, có thể lấy cực trị nhanh nhưng chưa định vị được một id bất kỳ nếu không có chỉ mục bổ sung. Mảng theo một thứ tự cố định cũng phát sinh chi phí dịch phần tử khi thêm/xóa. Đây là xung đột về access pattern, không phải hai chức năng không thể cùng tồn tại. Cần nhóm xác nhận cặp xung đột chính thức trong D2/D3.

## 3. So sánh theo 7 tiêu chí (Chương 16)

Ký hiệu: n = số bệnh nhân đang chờ; k = số kết quả range; xét khóa có kích thước cố định, thao tác so sánh O(1); mảng động có chi phí append amortized. Ordered traversal dưới đây là duyệt theo khóa tổ chức của cấu trúc, không mặc nhiên là thứ tự ưu tiên. Hash giả định chaining; kỳ vọng nhanh chỉ khi phân bố băm tốt và hệ số tải được kiểm soát. Cột cuối là phương án kết hợp dự kiến, bao gồm chỉ mục id -> vị trí trong heap.

| Tiêu chí | Mảng không sắp xếp | Mảng sắp theo id | Mảng sắp theo ưu tiên | Hash theo id | Binary heap theo ưu tiên (không có map) | Hash + heap có map vị trí |
|---|---|---|---|---|---|---|
| 1. Find-by-key (id) | O(n) | O(log n) | O(n) | O(1) kỳ vọng; O(n) xấu nhất | O(n) | O(1) kỳ vọng; O(n) xấu nhất |
| 2. Find-by-position | O(1) theo chỉ số | O(1) theo chỉ số | O(1) theo chỉ số | Không có vị trí thứ tự tự nhiên | O(1) chỉ số mảng, không phải hạng ưu tiên | Tương tự heap; không hỗ trợ kth theo ưu tiên trực tiếp |
| 3. Insert/delete | Thêm amortized O(1); xóa theo id O(n) | O(n) do dịch phần tử | O(n) | O(1) kỳ vọng; O(n) xấu nhất | Thêm O(log n) amortized; xóa theo id O(n) do tìm vị trí | Thêm/xóa theo id O(log n) kỳ vọng/amortized với hai hash map tốt; xấu nhất xem dưới |
| 4. Ordered traversal | O(n log n) nếu cần sắp xếp | O(n) theo id; cần sort để theo ưu tiên | O(n) theo ưu tiên | Phải sắp xếp, O(m+n+n log n) với m bucket | Không có thứ tự toàn phần; sort bản sao O(n log n) | Tương tự heap; không dùng để trả toàn bộ thứ tự nhanh |
| 5. Range/neighbour query | Quét O(n) | Theo id O(log n+k) | Theo khóa ưu tiên O(log n+k) | Quét O(m+n) | Quét O(n), có thể cắt nhánh trong vài trường hợp | Không tối ưu cho range; quét hoặc bổ sung chỉ mục |
| 6. Extremes (ưu tiên) | Tìm O(n) | Tìm O(n) | Xem O(1); lấy ở cuối O(1) nếu tổ chức phù hợp | Quét O(m+n) | Xem root O(1); pop O(log n) | Xem root O(1); call_next O(log n) kỳ vọng |
| 7. Worst-case / average-case | Tìm/xóa O(n) | Tìm O(log n), cập nhật O(n) | Cập nhật O(n), tìm theo id O(n) | O(n) khi va chạm nặng; phụ thuộc tải | Sift tối đa O(log n); resize mảng có thể O(n); tìm id O(n) | Phụ thuộc chất lượng cả hai hash map; có thể O(n log n) nếu mỗi cập nhật map trong sift tốn O(n); resize cũng có thể tăng chi phí |

Ghi chú: nếu xóa phần tử đã biết vị trí trong mảng không sắp xếp, có thể đổi với phần tử cuối để xóa O(1), nhưng chi phí tìm theo id vẫn O(n). Heap không có map chỉ cần O(log n) để xóa khi đã biết chính xác index, song TC2 nhận id chứ không nhận index. Với m bucket cố định, expected chaining lookup phụ thuộc hệ số tải n/m; không được tự động coi là O(1) khi n tăng tùy ý.

## 4. Quy trình quyết định Q1–Q4

### Q1 — Có cần thứ tự không?

TC2 không yêu cầu trả toàn bộ dữ liệu theo thứ tự, nhưng không được phá thứ tự phục vụ của MC2 sau khi xóa. MC2 cần lấy lặp lại phần tử cực trị; không yêu cầu sắp xếp toàn bộ danh sách ở mỗi lần gọi. Do đó cấu trúc phải hỗ trợ vừa định vị theo id, vừa duy trì cực trị theo (urgency, seq).

### Q2 — Loại key là gì, workload ra sao?

Khóa tra cứu/xóa là id dạng chuỗi, còn khóa ưu tiên là cặp số (urgency, seq). Dữ liệu thay đổi khi add, call_next, update_urgency, leave; seq không đổi khi cập nhật mức khẩn. So với mảng đã sắp xếp, việc không phải dịch nhiều bản ghi sau mỗi thay đổi là có lợi. Chỉ mục theo id giúp định vị đúng người; cấu trúc cực trị giúp phục vụ nhanh ca tiếp theo. Chỉ mục vị trí giúp xóa/cập nhật phần tử bất kỳ mà không quét heap.

### Q3 — Có chấp nhận được worst-case không?

Đối với dữ liệu mô phỏng thông thường, có thể chấp nhận đánh đổi chi phí kỳ vọng của hash để cải thiện các thao tác phổ biến, nhưng cần kiểm tra phân bố bucket và mức tải. Không có cơ sở khẳng định hệ thống đáp ứng deadline thời gian thực. Nếu hash va chạm nhiều, lookup hoặc cập nhật vị trí có thể suy giảm đáng kể. Nếu yêu cầu chuyển sang latency xấu nhất được bảo đảm, cần xem xét chỉ mục cây cân bằng và thiết kế lại cách phối hợp hoặc phương án khác phù hợp hơn.

### Q4 — Các yếu tố phi tiệm cận là gì?

Cần tính bộ nhớ phụ O(n+m) cho các chỉ mục và bucket, chi phí sao chép chuỗi, tham chiếu đối tượng Python, bản sao dataclass và cấp phát bộ nhớ, số lần swap/cập nhật map, tính dễ kiểm thử, tính dễ bảo trì, và nguy cơ mất đồng bộ. Mảng heap có locality tốt hơn cấu trúc nhiều node rời nhưng hiệu năng thực tế phải đo. Với quy mô nhỏ, bản đơn giản có thể đủ nhanh và dễ bảo trì hơn.

## 5. Quyết định dự kiến sau so sánh

Chọn kết hợp hash table theo id và binary heap theo ưu tiên, với hash map id -> vị trí trong heap. Hash chính hỗ trợ MC1 và xác nhận TC2; heap cung cấp MC2, TC1 và xóa ca bất kỳ của TC2; map vị trí cho phép định vị trực tiếp node trong heap. Recent buffer phục vụ TC3 độc lập với tập chờ.

### 5.1. Bất biến và cách giữ đồng bộ

Sau mỗi thao tác hoàn tất thành công:

1. Tập id trong hash chính bằng tập id trong heap; không có id trùng trong tập chờ.
2. Với mỗi id, bản ghi trong hash và heap có cùng dữ liệu; hợp đồng dự kiến dùng chung đối tượng để tránh hai bản sao urgency lệch nhau.
3. Heap property luôn đúng: node cha không có ưu tiên thấp hơn node con theo comparator.
4. Với mỗi vị trí i của heap, position_map[heap[i].id] = i; không có id dư trong map.
5. Recent ghi các ca đã được gọi theo thứ tự gần nhất, giới hạn dung lượng; leave không tự thêm bản ghi.

Engine sở hữu việc phối hợp; TV2 sở hữu heap property và position_map. Không quét toàn bộ hai cấu trúc trong mọi truy vấn chính; kiểm tra bất biến toàn cục trong test/debug riêng để không làm biến đổi độ phức tạp.

### 5.2. Thuật toán TC2 (leave)

```text
leave(id):
    kiểm tra id hợp lệ
    patient = hash.get(id)
    nếu patient không tồn tại: trả None
    removed = heap.remove(id)
    kiểm tra removed đúng là patient
    removed_hash = hash.remove(id)
    kiểm tra removed_hash đúng là patient
    trả bản sao patient
```

Trong heap.remove, TV2 dùng map vị trí tìm index, đổi node cần xóa với node cuối nếu cần, xóa node cuối và sửa map, sau đó sift lên hoặc xuống tùy quan hệ ưu tiên. Xóa ca đang ở root có thể thay đổi ca ưu tiên tiếp theo; xóa một ca khác vẫn phải bảo đảm heap property. Hai cấu trúc cùng loại id nên bất biến tập id được duy trì khi các module tuân thủ hợp đồng. Đây là lập luận cho thao tác thành công đơn luồng, không phải bảo đảm transaction nếu có lỗi bất ngờ giữa chừng.

### 5.3. Luồng các chức năng liên quan

| Engine API | Luồng xử lý | Chi phí kỳ vọng, với hash tốt |
|---|---|---|
| add | Kiểm tra id, thêm hash, push heap | O(log n) amortized |
| find | get hash chính | O(1) |
| call_next | pop heap, xóa hash, push recent cố định | O(log n) |
| update_urgency | get hash, heap cập nhật và sift, hash thấy cùng đối tượng | O(log n) |
| leave | get hash, heap.remove theo map, xóa hash | O(log n) |
| latest(k) | Đọc tối đa k bản ghi từ recent | O(min(k, c)) với c là dung lượng |

Các chi phí trên là lý thuyết có điều kiện, chưa phải số liệu đo. ID chuỗi dài L còn có chi phí băm/so sánh phụ thuộc L. Bản nháp Engine tạo snapshot khi trả kết quả, không sao chép toàn bộ tập chờ ở các thao tác chính.

### 5.4. Cảnh báo đối với hàm băm được phân công

TV1 dự kiến cộng mã ký tự id rồi lấy modulo. Nếu mã bệnh nhân có cùng tiền tố và d chữ số thập phân cố định, tổng ký tự chỉ thay đổi theo tổng các chữ số, có tối đa 9d+1 giá trị. Ví dụ d=5 thì có tối đa 46 tổng, dù tăng số bucket lên hàng chục nghìn. Vì vậy chọn nhiều bucket không tự giải quyết va chạm cho mã tuần tự. CSV TV4 xác nhận dạng BN000001 với sáu chữ số. Giới hạn lý thuyết là 55 tổng chữ số khác nhau. TV4 thông báo thực nghiệm 100k chỉ vào 45 ô, max chain khoảng 6000; hash đa thức 31 cho max chain 4. Đây là số liệu do TV4 thông báo, chưa có mã/hash configuration để tái lập đúng kết quả. Đề nghị TV1/TV5 kiểm tra số bucket được dùng, max chain, hệ số tải, so sánh với hash trộn có xét vị trí ký tự nếu nhóm cho phép. Nếu giữ nguyên hàm băm, D3 và benchmark phải trình bày đúng suy giảm; không cam kết O(1) vô điều kiện. Điều này cũng ảnh hưởng map id -> vị trí của TV2.

## 6. Phương án bị loại và điều kiện thay đổi lựa chọn

- **Mảng không sắp xếp:** đơn giản, ít bộ nhớ phụ, phù hợp baseline; nhưng tìm id và tìm ca ưu tiên nhất đều phải quét, không phù hợp workload lặp trên quy mô lớn.
- **Mảng sắp theo id:** tra cứu binary search O(log n), song không duy trì cực trị theo urgency; xóa/chèn dịch O(n).
- **Mảng sắp theo ưu tiên:** lấy ca ở đầu/cuối nhanh, nhưng tìm id không có thứ tự phù hợp và thay đổi urgency có thể cần dịch nhiều phần tử.
- **Hash đơn lẻ:** tra cứu và xóa theo id tốt khi hash tốt, nhưng tìm ca ưu tiên phải quét.
- **Heap đơn lẻ không có map vị trí:** pop nhanh, nhưng xóa/cập nhật theo id phải quét. Thêm map là một lựa chọn kết hợp, không còn là heap thuần.
- **Cây tìm kiếm cân bằng đơn lẻ:** nếu khóa là id, không trực tiếp tổ chức theo urgency; nếu khóa là ưu tiên, không thể tìm id đơn lẻ theo thứ tự cây một cách hiệu quả. Cây có augmentation hoặc phối hợp chỉ mục là một thiết kế khác có thể xem xét, không khẳng định mọi thiết kế cây đều kém hơn. Việc duy trì cây cần thêm độ phức tạp cài đặt; nhóm ưu tiên mô hình đang được phân công sau khi kiểm chứng các tiêu chí.

Trade-off: chấp nhận bộ nhớ bổ sung và chi phí đồng bộ để hỗ trợ đồng thời tra cứu, xóa theo mã và gọi theo ưu tiên. Thiết kế có thể không còn phù hợp nếu dữ liệu nhỏ và truy vấn hiếm, cần range/ordered traversal theo nhiều trường, yêu cầu độ trễ worst-case chặt, có nhiều luồng cập nhật đồng thời, hoặc hàm hash suy giảm nặng. Khi đó phải đánh giá lại chứ không giữ thiết kế bằng mọi giá.

## 7. Kiến trúc ba tầng (Mục 7)

```mermaid
flowchart TD
    U[Nhân viên phòng khám] --> CLI[Presentation: CLI - TV4]
    CLI --> E[DSA Core: engine.py - TV3]
    E --> H[Hash table - TV1]
    E --> P[Binary heap - TV2]
    P --> M[Map id sang vị trí trong heap]
    E --> R[Recent buffer - TV4]
    CLI --> S[Persistence: Storage - TV4]
    S --> F[(CSV)]
```

Luồng nạp: CLI/điểm khởi động gọi storage.load, nhận bản ghi, gọi Engine.add từng bản ghi. Luồng lưu: lấy snapshot qua Engine.waiting_records, truyền cho storage.save. CLI chỉ nhận/hiển thị dữ liệu, không tự tìm ca ưu tiên hay lọc CSV theo id. Storage chỉ đọc/ghi; mọi MC/TC do DSA core xử lý. TV5 dùng Engine để kiểm thử và benchmark ngoài luồng nghiệp vụ. Sơ đồ và API cần đồng bộ với phần kiến trúc của TV4 trước khi nộp.

## 8. Kế hoạch kiểm thử ban đầu

Bản nháp Engine có test dùng test doubles cho add/find, trùng id, ưu tiên và tie-break, tăng/giảm urgency, leave, rỗng, mã thiếu, input sai, recent và chuỗi thao tác hỗn hợp. Test so sánh tập id và tham chiếu bản ghi giữa các double. Khi module thật đến, phải kiểm tra thêm heap property, position_map, va chạm hash, xóa root/giữa/cuối, các thao tác sau resize và tích hợp CLI/CSV. Cần ghi nhật ký lỗi thật và chạy lại test.

Bằng chứng hiệu năng: TV5 thực hiện find/call_next so với baseline ở 10k/100k theo kế hoạch nhóm. Để biện minh riêng TC2, đề xuất thêm phép đo leave theo id và kiểm tra đúng đắn sau xóa, nếu nhóm có thời gian. Kết quả thực nghiệm của hệ thống thật đã có ở mục 10.

## 9. Các việc phải hoàn thành trước khi gửi TV1

- Đối chiếu D2 và Chương 16, xác nhận cặp xung đột, tiêu chí và workload.
- Chốt interface với TV1/TV2/TV4/TV5 và cập nhật các giả định.
- Tự trace các thao tác, rà lại bảng Big O và sửa nội dung không phù hợp với cài đặt thật.
- Bổ sung bằng chứng test, kết quả thực nghiệm nếu có và thống nhất sơ đồ với TV4.
- Ghi nhận hỗ trợ AI trong D7; không trình bày bản nháp như phần tự viết đã được kiểm chứng khi chưa thực hiện việc đó.

**Căn cứ:** Đề bài DASA230179 do người dùng cung cấp, mục 5.1–5.4, 6.1–6.2, 7, 9, 12, 18; bảng phân công TV1–TV5. Phần phân tích, hợp đồng và đề xuất kiểm thử là bản nháp hỗ trợ TV3, không phải nội dung nguyên văn của giảng viên.

## 10. Kết quả tích hợp và benchmark

Schema CSV đã xác nhận: id, name, urgency 1–5, seq tăng dần; ưu tiên urgency lớn, hòa thì seq nhỏ. CLI cấp seq, gọi Engine; persistence không gọi Engine. Recent mặc định 10, mới nhất trước. Engine Python dùng cùng tham chiếu Patient nội bộ và trả bản sao dataclass hoặc None. Ở lần kiểm thử ban đầu, module TV4 đã tích hợp và Hash/Heap còn là test doubles. Engine đánh dấu không an toàn khi mutation phát sinh ngoại lệ và chặn các thao tác tiếp theo, kể cả lưu snapshot; không rollback.

### Kiểm thử với module thật

Lần xác minh ngày 21/12/2026 dùng [main tại `14e9c4b`](https://github.com/leminhhau-24110209/dsa-do-an/commit/14e9c4b98a610f28217b5b6e63e025ca93495058). Engine kết nối HashTable TV1, Heap TV2, storage, RecentBuffer và CLI của TV4. Hai bộ CSV 10k và 100k đều đạt kiểm thử tra cứu, đổi mức khẩn, gọi theo ưu tiên và `seq`, hủy lượt chờ, giới hạn 10 ca gần nhất, lưu rồi đọc lại. Script cũng kiểm tra heap property và map vị trí sau thao tác. Xem [nhật ký tích hợp](integration_log.md) để chạy lại.

### Kết quả TV5

Đơn vị là µs/thao tác, lấy trung bình 5 lượt, mỗi lượt 200 thao tác. `naive_list` và `engine_heap_hash` dùng hai CSV TV4. Script dùng cùng seed cho mỗi lượt và dựng hàng đợi ngoài vùng đo.

| Quy mô | Thao tác | Naive | Engine | Naive / Engine |
|---:|---|---:|---:|---:|
| 10.000 | `find` | 120.168 | 4.294 | 27.99× |
| 10.000 | `call_next` | 494.909 | 77.714 | 6.37× |
| 10.000 | `update_priority` | 208.301 | 13.977 | 14.90× |
| 100.000 | `find` | 1291.857 | 3.213 | 402.07× |
| 100.000 | `call_next` | 6571.842 | 94.998 | 69.18× |
| 100.000 | `update_priority` | 1501.976 | 10.430 | 144.01× |

Trong phép đo này, bản tích hợp nhanh hơn ở cả ba thao tác được đo. `update_priority` tương ứng TC1. Cần phép đo riêng cho `leave` nếu muốn định lượng TC2. [CSV benchmark TV5](https://github.com/leminhhau-24110209/dsa-do-an/blob/14e9c4b98a610f28217b5b6e63e025ca93495058/do-an/An%20-%2024110156/bench/results_tv5.csv)
