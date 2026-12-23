"""Phân trang kết quả tìm chuyến của FUTA."""

KEYS = {"giá tăng": lambda t: t[2], "giờ sớm": lambda t: t[1], "nhiều ghế trống": lambda t: -t[3]}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def page_count(total, size):
    """Số trang cần để hiện total chuyến, mỗi trang size chuyến (total = 0 thì 0 trang)."""
    # Chia lấy phần nguyên và cộng thêm một trang nếu còn dư.
    return (total + size - 1) // size if total > 0 else 0


def get_page(trips, criterion, page, size):
    """List dòng của trang page (đếm từ 1), hoặc list một dòng thông báo."""
    # B1: Kiểm tra kích thước trước mọi điều kiện khác.
    if not isinstance(size, int) or not 1 <= size <= 50:
        return ["Kích thước trang phải từ 1 đến 50"]

    # B2: Chuẩn hóa tiêu chí rồi kiểm tra có trong KEYS hay không.
    normalized_criterion = normalize(criterion)
    if normalized_criterion not in KEYS:
        return ["Tiêu chí không hợp lệ: %s" % criterion]

    # B3: Sau khi tiêu chí hợp lệ mới kiểm tra danh sách rỗng.
    if not trips:
        return ["Không có chuyến"]

    # B4: Tính số trang và xác thực chỉ số trang.
    total_pages = page_count(len(trips), size)
    if not isinstance(page, int) or page < 1 or page > total_pages:
        return ["Trang %s không tồn tại (có %d trang)" % (page, total_pages)]

    # B5: sorted tạo danh sách mới và ổn định, không thay đổi thứ tự trips gốc.
    sorted_trips = sorted(trips, key=KEYS[normalized_criterion])

    # B6: Chuyển trang (đếm từ 1) thành lát cắt chỉ số (đếm từ 0).
    start = (page - 1) * size
    end = min(start + size, len(sorted_trips))
    page_trips = sorted_trips[start:end]

    # B7: Số thứ tự tính trên toàn bảng, không bắt đầu lại từ 1 ở mỗi trang.
    return [
        "%d. %s %s %d nghìn, %d ghế" % (start + index + 1, code, hour, price, seats)
        for index, (code, hour, price, seats) in enumerate(page_trips)
    ]


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 5), ("FT101", "05:30", 250, 12), ("FT108", "06:30", 290, 12),
             ("FT103", "09:15", 250, 0), ("FT102", "07:00", 310, 20), ("FT110", "10:00", 275, 12),
             ("FT112", "22:00", 250, 8)]
    for page in (1, 2, 3):
        print("Trang", page, "|", " | ".join(get_page(trips, "Giá tăng", page, 3)))
    print(" | ".join(get_page(trips, "nhiều ghế trống", 1, 4)))
    print(get_page(trips, "giá tăng", 4, 3), get_page(trips, "giá tăng", 1, 0))
    print(get_page([], "giờ sớm", 1, 5), get_page(trips, "rẻ nhất", 1, 5))
