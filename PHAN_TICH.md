# Phân tích và thiết kế: phân trang kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `page_count(total, size)` | `total`: số nguyên không âm, số chuyến; `size`: số nguyên dương, số chuyến mỗi trang | Số nguyên là số trang. Ví dụ `page_count(7, 3) == 3`, `page_count(0, 3) == 0`. | Không dùng số thực. Hàm được gọi với size hợp lệ từ `get_page`; với dữ liệu nghiệp vụ, total không âm và size dương. |
| `get_page(trips, criterion, page, size)` | `trips`: list tuple `(mã: str, giờ: str, giá: int, ghế trống: int)`; `criterion`: str; `page`: số nguyên, trang bắt đầu từ 1; `size`: số nguyên, từ 1 đến 50 | List các chuỗi định dạng `"k. MÃ HH:MM GIÁ nghìn, GHẾ ghế"`. Số thứ tự k tính trên toàn bảng. | Theo đúng thứ tự: size sai trả `["Kích thước trang phải từ 1 đến 50"]`; criterion không có trong KEYS trả `["Tiêu chí không hợp lệ: ..."]`; trips rỗng trả `["Không có chuyến"]`; page ngoài 1..số trang trả `["Trang ... không tồn tại (có ... trang)"]`. |

Tiêu chí được chuẩn hóa bằng `strip().lower()`, nên `" Nhiều ghế trống "` và `"NHIỀU GHẾ TRỐNG"` đều hợp lệ. Giá trị khóa lấy trực tiếp từ `KEYS`: giá tăng dùng giá; giờ sớm dùng chuỗi giờ định dạng HH:MM; nhiều ghế trống dùng số âm của số ghế để sắp xếp giảm dần.

## 2. Công thức số trang và vị trí

Không dùng phép chia thực. Với total chuyến và size chuyến mỗi trang:

```python
pages = (total + size - 1) // size
```

Riêng total bằng 0 thì kết quả là 0. Công thức tương đương chia lấy phần nguyên và làm tròn lên.

Với trang page (đếm từ 1), vị trí đầu theo chỉ số Python (đếm từ 0) là:

```python
start = (page - 1) * size
```

Vị trí kết thúc không bao gồm là:

```python
end = min(start + size, total)
```

Lấy trang bằng lát cắt `sorted_trips[start:end]`. Ví dụ size = 3:

| total | Tính số trang | Kết quả |
|---:|---:|---:|
| 0 | 0 | 0 trang |
| 1 | (1 + 3 - 1) // 3 = 1 | 1 trang |
| 3 | (3 + 3 - 1) // 3 = 1 | 1 trang |
| 4 | (4 + 3 - 1) // 3 = 2 | 2 trang |
| 7 | (7 + 3 - 1) // 3 = 3 | 3 trang |

Với 7 chuyến, size 3: trang 1 lấy chỉ số [0:3], trang 2 lấy [3:6], trang 3 lấy [6:7]. Vì vậy trang cuối có một chuyến và số thứ tự của nó là 7.

## 3. Giải thuật get_page và lưu đồ

Thực hiện tuần tự, không đổi thứ tự list gốc:

1. **B1:** Kiểm tra size. Nếu không phải số nguyên từ 1 đến 50, trả thông báo kích thước.
2. **B2:** Chuẩn hóa criterion bằng `normalize`; nếu không có trong `KEYS`, trả thông báo tiêu chí gốc.
3. **B3:** Nếu trips rỗng, trả `Không có chuyến`.
4. **B4:** Tính `total_pages = page_count(len(trips), size)`. Nếu page nhỏ hơn 1 hoặc lớn hơn total_pages, trả thông báo trang.
5. **B5:** Dùng `sorted(trips, key=KEYS[normalized_criterion])`. `sorted` tạo list mới và là sắp xếp ổn định.
6. **B6:** Tính start, end rồi cắt đúng phần tử của trang.
7. **B7:** Định dạng từng chuyến. Số thứ tự là `start + index + 1`, không đặt lại từ 1 ở mỗi trang.

Lưu đồ:

```mermaid
flowchart TD
    A([Bắt đầu]) --> B{size từ 1 đến 50?}
    B -- Không --> C[Trả lỗi kích thước]
    B -- Có --> D{criterion hợp lệ sau chuẩn hóa?}
    D -- Không --> E[Trả lỗi tiêu chí]
    D -- Có --> F{trips rỗng?}
    F -- Có --> G[Trả Không có chuyến]
    F -- Không --> H[Tính total_pages]
    H --> I{page trong khoảng 1..total_pages?}
    I -- Không --> J[Trả lỗi trang]
    I -- Có --> K[sorted với key trong KEYS]
    K --> L[Tính start và end, cắt trang]
    L --> M[Định dạng số thứ tự toàn bảng]
    M --> N([Trả list dòng])
```

## 4. Vì sao cần cách xếp ổn định

Sắp xếp ổn định giữ nguyên thứ tự tương đối ban đầu của các phần tử có cùng khóa. Ví dụ ba chuyến mở bán theo thứ tự:

| Thứ tự đầu vào | Mã | Giá |
|---:|---|---:|
| 1 | A | 250 |
| 2 | B | 250 |
| 3 | C | 250 |

Với size = 2, cách xếp ổn định cho trang 1 là A, B và trang 2 là C. Nếu thuật toán không ổn định đổi thứ tự các chuyến bằng giá thành C, A, B ở lần gọi thứ nhất, nhưng thành A, B, C ở lần gọi tiếp theo, khách có thể thấy một mã ở trang 1 lần trước rồi xuất hiện ở trang 2 lần sau. Khi ghép các trang được lấy ở hai lần gọi, có thể bị trùng mã và thiếu mã khác.

Dùng `sorted` với cùng key trên cùng dữ liệu đầu vào đảm bảo nhóm có khóa bằng nhau luôn giữ thứ tự mở bán. Không dùng `list.sort()` vì yêu cầu không sửa list chuyến đầu vào; `sorted` tạo danh sách mới.

## 5. Bộ dữ liệu thử

Các kết quả mong đợi dưới đây được tính từ dữ liệu và công thức trước khi chạy. Kết quả chạy thật được đối chiếu với sáu test có sẵn trong `test_phan_trang.py`.

| # | Đầu vào / tình huống | Kết quả mong đợi tính tay | Kết quả chạy thật |
|---:|---|---|---|
| 1 | `page_count(total, 3)`, total lần lượt 0, 1, 3, 4, 7 | `[0, 1, 1, 2, 3]` | `[0, 1, 1, 2, 3]` |
| 2 | 7 chuyến, tiêu chí giá tăng, size 3, lấy trang 1, 2, 3 | Trang 1: FT101, FT103, FT112; trang 2: FT110, FT105, FT108; trang 3: FT102 với số thứ tự 7 | Đúng ba trang như mong đợi |
| 3 | Tiêu chí `" Nhiều ghế trống "`, size 4 | FT102, FT101, FT108, FT110 | Đúng thứ tự như mong đợi |
| 4 | Trang 4 hoặc trang 0 của 7 chuyến, size 3; đồng thời size 0 hoặc 51 | Trang 4: `Trang 4 không tồn tại (có 3 trang)`; trang 0: tương tự; size sai luôn báo kích thước trước | Các thông báo khớp test |
| 5 | List rỗng + tiêu chí sai; list rỗng + tiêu chí đúng | Lần lượt báo tiêu chí không hợp lệ và `Không có chuyến` | Các thông báo khớp test |
| 6 | 41 chuyến có khóa trùng, ghép tất cả trang size 6 và so sánh list ban đầu | Mỗi mã xuất hiện đúng một lần, đúng thứ tự ổn định; list gốc không đổi | Test đối chiếu danh sách đã sort và xác nhận list gốc không đổi: đạt |
| 7 | 10.000 chuyến, đọc 100 trang, size 50 | Hoàn thành dưới 3 giây theo ngưỡng đề bài | Test thời gian: đạt |

Kịch bản chạy thử `python phan_trang.py` cho kết quả:

```text
Trang 1 | 1. FT101 05:30 250 nghìn, 12 ghế | 2. FT103 09:15 250 nghìn, 0 ghế | 3. FT112 22:00 250 nghìn, 8 ghế
Trang 2 | 4. FT110 10:00 275 nghìn, 12 ghế | 5. FT105 13:00 290 nghìn, 5 ghế | 6. FT108 06:30 290 nghìn, 12 ghế
Trang 3 | 7. FT102 07:00 310 nghìn, 20 ghế
1. FT102 07:00 310 nghìn, 20 ghế | 2. FT101 05:30 250 nghìn, 12 ghế | 3. FT108 06:30 290 nghìn, 12 ghế | 4. FT110 10:00 275 nghìn, 12 ghế
['Trang 4 không tồn tại (có 3 trang)'] ['Kích thước trang phải từ 1 đến 50']
['Không có chuyến'] ['Tiêu chí không hợp lệ: rẻ nhất']
```

## 6. Độ phức tạp

Gọi n là số chuyến và s là kích thước trang. Một lần gọi `get_page` cần:

- Chuẩn hóa và kiểm tra điều kiện: O(1).
- `sorted` toàn bộ n chuyến: O(n log n) thời gian.
- Cắt và định dạng tối đa s chuyến: O(s).
- Danh sách đã sắp xếp mới chiếm O(n) bộ nhớ; phần trang chiếm O(s).

Vì vậy, thời gian một lần gọi là **O(n log n + s)**, thường viết gọn là **O(n log n)**; bộ nhớ phụ là **O(n)**.

Nếu khách đọc liên tiếp p trang và mỗi lần đều gọi lại hàm trên toàn bộ list, tổng thời gian là **O(p × (n log n + s))**, bộ nhớ tạm mỗi lần là O(n). Ý tưởng giảm chi phí: lưu/cache danh sách đã sắp xếp theo tiêu chí (và chỉ tính lại khi dữ liệu chuyến hoặc tiêu chí thay đổi), sau đó mỗi lần lấy trang chỉ cần cắt O(s) phần tử. Có thể kết hợp cache với mã phiên bản dữ liệu để tránh dùng kết quả cũ.
