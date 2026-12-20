# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `match_v1` | `requests`: `list[tuple[str, str, str]]` gồm `(mã_khách, điểm_đón, điểm_đến)` | Tuple `(pairs, waiting)`: `pairs` là `list[tuple[str, str]]` theo thứ tự ghép; `waiting` là `list[str]` theo thứ tự đặt | Chiều ngược `Y -> X` không ghép với `X -> Y`; viết khác hoa/thường hoặc dư khoảng trắng vẫn khớp nhờ `route_of`; cùng khách gửi lặp cùng tuyến bị bỏ qua (không tự ghép); rỗng trả `([], [])`; 100.000 yêu cầu đúng logic nhưng chạy chậm `O(n²)` |
| `match_v2` | `requests`: `list[tuple[str, str, str]]` | Cùng cấu trúc và giá trị với `match_v1` | Xử lý giống hệt `match_v1` cho cả 5 bẫy; với 100.000 yêu cầu chạy trong `O(n)` (< 1 giây) |
| `match_lines` | `requests`: `list[tuple[str, str, str]]` | `list[str]` gồm các dòng `"Ghép <A> + <B>"` và dòng cuối `"Còn chờ: <danh sách>"` | Danh sách rỗng hoặc không ai còn chờ: dòng cuối là `"Còn chờ: không có"`; 100.000 yêu cầu hoàn tất dưới 1 giây nhờ gọi `match_v2` |

## 2. Giải pháp 1

Ý tưởng: Duyệt từng yêu cầu theo thứ tự đặt và duy trì một danh sách chờ `waiting_items` lưu các cặp `(route, customer_id)`. Với mỗi yêu cầu mới, quét tuyến tính `waiting_items` để tìm tuyến trùng khớp; nếu có và khác mã khách thì xoá khỏi danh sách chờ và ghi cặp ghép, ngược lại nếu chưa có thì thêm vào cuối `waiting_items`.

Minh họa trên ví dụ ở mục 1:
- `("KH01", "Mỹ Đình", "Nội Bài")` → tuyến `("MỸ ĐÌNH", "NỘI BÀI")` chưa có trong list → thêm vào `waiting_items`.
- `("KH03", "mỹ đình ", "nội bài")` → chuẩn hoá thành `("MỸ ĐÌNH", "NỘI BÀI")`, duyệt thấy `KH01` → ghép `("KH01", "KH03")` và xoá `KH01`.
- `("KH04", "Nội Bài", "Mỹ Đình")` → tuyến `("NỘI BÀI", "MỸ ĐÌNH")` khác chiều nên không khớp → thêm vào `waiting_items`.

Mã giả:
```text
pairs = []
waiting_items = []
for (cid, pickup, dropoff) in requests:
    route = route_of(pickup, dropoff)
    tìm chỉ số idx đầu tiên trong waiting_items có waiting_route == route
    if tìm thấy idx:
        waiting_id = waiting_items[idx].cid
        if waiting_id != cid:
            xoá phần tử idx khỏi waiting_items
            pairs.append((waiting_id, cid))
    else:
        waiting_items.append((route, cid))
return (pairs, [cid for (_, cid) in waiting_items])
```

## 3. Giải pháp 2

Ý tưởng: Dùng bảng băm (`dict`) `waiting_by_route` ánh xạ trực tiếp từ `route` (tuple chuẩn hoá) sang `customer_id` đang chờ. Mỗi yêu cầu chỉ cần tra cứu khoá `route` trong `O(1)` trung bình để quyết định ghép cặp (xoá khoá), bỏ qua tự ghép, hoặc thêm mới vào `dict`; Python 3.7+ giữ thứ tự chèn của `dict` nên `list(waiting_by_route.values())` vẫn đúng thứ tự đặt.

Minh họa trên ví dụ ở mục 1:
- `KH01` → gán `waiting_by_route[("MỸ ĐÌNH", "NỘI BÀI")] = "KH01"`.
- `KH03` → tra trực tiếp khoá `("MỸ ĐÌNH", "NỘI BÀI")` thấy `"KH01"` → ghi cặp `("KH01", "KH03")` và `del` khoá đó.
- `KH04` → tra khoá `("NỘI BÀI", "MỸ ĐÌNH")` không có → thêm vào `waiting_by_route`.

Mã giả:
```text
pairs = []
waiting_by_route = {}
for (cid, pickup, dropoff) in requests:
    route = route_of(pickup, dropoff)
    if route in waiting_by_route:
        waiting_id = waiting_by_route[route]
        if waiting_id != cid:
            del waiting_by_route[route]
            pairs.append((waiting_id, cid))
    else:
        waiting_by_route[route] = cid
return (pairs, list(waiting_by_route.values()))
```

## 4. Đo thời gian và số thao tác

Đo trên trường hợp xấu nhất: `n` yêu cầu trên `n` tuyến đôi một khác nhau (`timeit`, `number=1`).

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 2.000 | 0,0935 | 0,0004 | 1.999.000 | 2.000 |
| 4.000 | 0,3822 | 0,0009 | 7.998.000 | 4.000 |
| 8.000 | 1,5486 | 0,0019 | 31.996.000 | 8.000 |

Phiên bản Python và máy đo: Python 3.13.12, Windows 11 (NT 10.0.26200).

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | `O(n²)` (mỗi yêu cầu duyệt tuyến tính danh sách chờ) | `O(n)` trung bình (tra cứu, thêm, xoá trên `dict` là `O(1)`) |
| Bộ nhớ phụ (Big-O) | `O(n)` | `O(n)` |
| Kết quả đo | `n` tăng gấp đôi → thời gian tăng ~4 lần (`0,0935 → 0,3822 → 1,5486 s`); ở `n = 8.000` đã vượt 1,5 giây | `n` tăng gấp đôi → thời gian tăng ~2 lần (`0,0004 → 0,0009 → 0,0019 s`); ở `n = 8.000` nhanh hơn GP1 ~815 lần |
| Dễ đọc, dễ bảo trì | Đơn giản, dễ hiểu với dữ liệu nhỏ | Rất gọn, rõ ràng, sát nghĩa ánh xạ `route -> khách chờ` |
| Phù hợp với bối cảnh | Không đạt yêu cầu 100.000 yêu cầu dưới 1 giây | Đáp ứng tức thì 100.000 yêu cầu trong giờ cao điểm |

Giải pháp được chọn và lý do: Chọn **Giải pháp 2 (`match_v2`)** cho hàm hiển thị `match_lines` vì cùng độ phức tạp bộ nhớ phụ `O(n)` nhưng nhanh vượt trội (`O(n)` so với `O(n²)`), giữ nguyên thứ tự đặt và vượt dễ dàng yêu cầu ghép 100.000 yêu cầu trong dưới 1 giây.

## 6. Chạy tay

| Yêu cầu | Giải pháp 1 (hàng chờ) | Giải pháp 2 (hàng chờ) | Cặp đã ghép |
|---|---|---|---|
| 1. `("KH01", "Mỹ Đình", "Nội Bài")` | `[KH01]` (0 phép so) | `{MĐ→NB: KH01}` (1 lần tra) | `[]` |
| 2. `("KH02", "Hoàn Kiếm", "Nội Bài")` | `[KH01, KH02]` (1 phép so) | `{MĐ→NB: KH01, HK→NB: KH02}` (1 lần tra) | `[]` |
| 3. `("KH03", "mỹ đình ", "nội bài")` | `[KH02]` (1 phép so) | `{HK→NB: KH02}` (1 lần tra) | `[(KH01, KH03)]` |
| 4. `("KH04", "Nội Bài", "Mỹ Đình")` | `[KH02, KH04]` (1 phép so) | `{HK→NB: KH02, NB→MĐ: KH04}` (1 lần tra) | `[(KH01, KH03)]` |
| 5. `("KH05", "Hoàn Kiếm", "Nội Bài")` | `[KH04]` (1 phép so) | `{NB→MĐ: KH04}` (1 lần tra) | `[(KH01, KH03), (KH02, KH05)]` |
| 6. `("KH06", "Mỹ Đình", "Nội Bài")` | `[KH04, KH06]` (1 phép so) | `{NB→MĐ: KH04, MĐ→NB: KH06}` (1 lần tra) | `[(KH01, KH03), (KH02, KH05)]` |
| 7. `("KH06", "Mỹ Đình", "Nội Bài")` | `[KH04, KH06]` (2 phép so, bỏ qua tự ghép) | `{NB→MĐ: KH04, MĐ→NB: KH06}` (1 lần tra, bỏ qua tự ghép) | `[(KH01, KH03), (KH02, KH05)]` |
| 8. `("KH07", "Cầu Giấy", "Hà Đông")` | `[KH04, KH06, KH07]` (2 phép so) | `{NB→MĐ: KH04, MĐ→NB: KH06, CG→HĐ: KH07}` (1 lần tra) | `[(KH01, KH03), (KH02, KH05)]` |

Số phép so sánh: giải pháp 1 là **9** phép so sánh tuyến, giải pháp 2 là **8** lần tra cứu bảng băm (1 lần/yêu cầu).
