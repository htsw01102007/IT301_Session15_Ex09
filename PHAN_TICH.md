# Phân tích và thiết kế: sổ tài xế

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `is_valid_code` | `code: str` (đã chuẩn hoá) | `True` nếu bắt đầu `"TX"` theo sau đúng 4 hoặc 5 chữ số ASCII | `False` với chuỗi rỗng, `"TX"`, `"TX123"`, `"TX123456"`, `"TX12A4"`, `"AB1234"` |
| `register` | `code: str`, `name: str` | `"Đã đăng ký <MA>: <tên>"`, lưu trạng thái mặc định `"Nghỉ"` | `"Mã không hợp lệ: <MA>"` nếu sai dạng; `"Mã đã tồn tại: <MA>"` nếu trùng (kể cả khác hoa/thường, thừa khoảng trắng), giữ nguyên tên cũ |
| `set_status` | `code: str`, `status: str` | `"<MA>: <trạng thái>"`, cập nhật bộ đếm sẵn sàng | `"Trạng thái không hợp lệ: <status>"` (kiểm tra trước khi tra mã); `"Không có tài xế <MA>"` nếu chưa có; đặt trùng trạng thái cũ không làm đổi bộ đếm |
| `lookup` | `code: str` | `"<MA> \| <tên> \| <trạng thái>"` | `"Không có tài xế <MA>"` nếu chưa đăng ký (đã chuẩn hoá mã trước khi tra) |
| `count_available` | Không có tham số | `int`: số tài xế đang ở trạng thái `"Sẵn sàng"` | Luôn trả đúng `self._available` trong `O(1)`, không bị lệch bởi lệnh bị từ chối hoặc đặt lặp |

## 2. Chạy tay set_status của kịch bản

Ban đầu sau 2 lệnh `register` thành công: `TX1001` (`Nghỉ`), `TX1002` (`Nghỉ`), bộ đếm `_available = 0`.

| Lệnh | Trạng thái TX1001 | Trạng thái TX1002 | Bộ đếm |
|---|---|---|---|
| `set_status("TX1001", "Sẵn sàng")` | `Sẵn sàng` | `Nghỉ` | `1` |
| `set_status("tx1002", "Sẵn sàng")` | `Sẵn sàng` | `Sẵn sàng` | `2` |
| `set_status("TX1002", "Đang chở khách")` | `Sẵn sàng` | `Đang chở khách` | `1` |
| `set_status("TX1001", "Sẵn sàng")` | `Sẵn sàng` | `Đang chở khách` | `1` (không đổi vì đã sẵn sàng) |
| `set_status("TX9999", "Nghỉ")` | `Sẵn sàng` | `Đang chở khách` | `1` (bị từ chối: không có tài xế) |
| `set_status("TX1001", "Bay")` | `Sẵn sàng` | `Đang chở khách` | `1` (bị từ chối: sai trạng thái) |

## 3. Giá trị lưu trong HashTable

Mỗi khoá `ma` (`str`) trong `HashTable` ánh xạ tới một `list` 2 phần tử `[name, status]` (ví dụ `["Nguyễn Văn An", "Nghỉ"]`). Vì `list` là kiểu khả biến (mutable), khi `set_status` lấy được tham chiếu `info = self._table.get(ma)`, chỉ cần sửa trực tiếp `info[1] = status` là cập nhật ngay dữ liệu trong bảng băm mà không cần gọi lại `put()` hay băm lại khoá.

Sau khi đăng ký `TX1001` và ` tx1002 ` trong bảng `capacity = 8`:
- Ô `4`: `[['TX1001', ['Nguyễn Văn An', 'Nghỉ']]]`
- Ô `5`: `[['TX1002', ['Trần Thị Bình', 'Nghỉ']]]`

## 4. Vì sao count_available là O(1)

`count_available()` được màn hình điều phối gọi liên tục mỗi giây, nên không được duyệt qua toàn bộ `n` tài xế trong bảng băm. Nếu duyệt cả bảng khi có `n = 100.000` tài xế và gọi `count_available()` `100.000` lần thì số phép so sánh lên tới $100.000 \times 100.000 = 10^{10}$ phép so sánh (`O(n × q)`), gây treo chương trình. Thay vào đó, `DriverRegistry` duy trì biến đếm `self._available`, chỉ `+1` khi chuyển từ trạng thái khác sang `"Sẵn sàng"` và `-1` khi rời `"Sẵn sàng"`, nhờ vậy `count_available()` chỉ `return self._available` trong **`O(1)`**.

## 5. Kiểm tra mã đã tồn tại

Trong `register`, ta chuẩn hoá mã bằng `ma = normalize(code)` **trước** rồi gọi `self._table.get(ma) is not None`. Nhờ `HashTable` băm trực tiếp khoá `ma` ra chỉ số ô (`_index`) và giữ hệ số tải `<= 0.75` (tự gấp đôi `_capacity`), phép tra cứu tốn trung bình **`O(1)`**. Phải chuẩn hoá trước để `" tx1002 "`, `"Tx1002"` và `"TX1002"` đều sinh cùng một chuỗi `"TX1002"`, cùng một chỉ số băm và không thể đăng ký trùng cùng một tài xế hai lần.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `register(" tx1002 ", "Bình")` rồi `lookup("Tx1002")` (Bẫy 1) | `"Đã đăng ký TX1002: Bình"` / `"TX1002 \| Bình \| Nghỉ"` | `"Đã đăng ký TX1002: Bình"` / `"TX1002 \| Bình \| Nghỉ"` |
| `register("TX1001", "An")` rồi `register("tx1001", "Cường")` (Bẫy 2) | `"Mã đã tồn tại: TX1001"`, tên vẫn là `"An"` | `"Mã đã tồn tại: TX1001"`, tên vẫn là `"An"` |
| `register("TX12a4", "X")`, `register("TX123", "X")`, `register("TX123456", "X")`, `register("", "X")` (Bẫy 3) | `"Mã không hợp lệ: <MA>"` | Đúng cả 4 trường hợp |
| `set_status("TX1001", "Sẵn sàng")` × 2, `set_status("TX1002", "Đang chở khách")`, `set_status("TX1001", "Bay")` (Bẫy 4) | Bộ đếm không tăng lặp, giảm đúng khi rời `"Sẵn sàng"`, không đổi khi lỗi | `count_available() == 1` |
| `set_status("TX9999", "Bay")` | `"Trạng thái không hợp lệ: Bay"` (kiểm trạng thái trước) | `"Trạng thái không hợp lệ: Bay"` |
| Đăng ký `100.000` tài xế, đổi trạng thái 1/2, gọi `count_available()` `100.000` lần (Bẫy 5) | Xong trong 3 giây, kết quả `50.000` | Đạt (`test_100000_tai_xe` pass) |

## 7. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `is_valid_code` | `O(1)` (mã hợp lệ dài cố định 6–7 ký tự) | `O(1)` |
| `register` | `O(1)` trung bình (tra cứu & `put` trên `HashTable` khi có hệ số tải `<= 0,75`; xấu nhất `O(n)` khi `_resize`) | `O(1)` trung bình (`O(n)` khi `_resize`) |
| `set_status` | `O(1)` trung bình (`get` + sửa `info[1]` trực tiếp) | `O(1)` |
| `lookup` | `O(1)` trung bình (`get` trên `HashTable`) | `O(1)` |
| `count_available` | `O(1)` (trả thẳng biến đếm `self._available`) | `O(1)` |
