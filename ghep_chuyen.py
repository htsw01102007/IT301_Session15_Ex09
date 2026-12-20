"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1 (duyệt tuyến tính danh sách chờ):
    Duyệt từng yêu cầu, tìm tuyến tương ứng trong list waiting_items.
    Độ phức tạp: thời gian O(n^2), bộ nhớ phụ O(n).
    """
    pairs = []
    waiting_items = []
    for customer_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        matched_index = -1
        for idx, (waiting_route, _) in enumerate(waiting_items):
            if waiting_route == route:
                matched_index = idx
                break
        if matched_index != -1:
            waiting_id = waiting_items[matched_index][1]
            if waiting_id == customer_id:
                continue
            waiting_items.pop(matched_index)
            pairs.append((waiting_id, customer_id))
        else:
            waiting_items.append((route, customer_id))
    return pairs, [customer_id for _, customer_id in waiting_items]


def match_v2(requests):
    """Giải pháp 2 (bảng băm dict theo tuyến):
    Ánh xạ trực tiếp route -> mã khách đang chờ, tra cứu và xóa O(1) trung bình.
    Dict Python 3.7+ giữ nguyên thứ tự chèn nên danh sách còn chờ đúng thứ tự đặt.
    Độ phức tạp: thời gian O(n) trung bình, bộ nhớ phụ O(n).
    """
    pairs = []
    waiting_by_route = {}
    for customer_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        if route in waiting_by_route:
            waiting_id = waiting_by_route[route]
            if waiting_id == customer_id:
                continue
            del waiting_by_route[route]
            pairs.append((waiting_id, customer_id))
        else:
            waiting_by_route[route] = customer_id
    return pairs, list(waiting_by_route.values())


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối (dùng match_v2 O(n))."""
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    if waiting:
        lines.append("Còn chờ: " + ", ".join(waiting))
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
