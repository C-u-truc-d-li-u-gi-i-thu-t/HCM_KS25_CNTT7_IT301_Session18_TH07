# Phân tích và thiết kế Shopee Flash Sale Merge CLI

## 1. Input và output

Mỗi đơn có dạng `(thời điểm, mã đơn, số lượng)`. Thời điểm dùng định dạng `HH:MM:SS`, vì vậy có thể so sánh chuỗi thời điểm theo thứ tự từ điển. Mỗi máy chủ cung cấp danh sách đã tăng dần theo thời điểm.

| Hàm hoặc chức năng | Input | Output và cách xử lý lỗi |
| --- | --- | --- |
| `make_servers()` | Không có | Hai danh sách mẫu A, B theo thứ tự thời gian. |
| `merge_v1(a, b)` | Hai danh sách đã xếp | Danh sách mới và số lần so sánh thời điểm; nối A trước B rồi dùng Merge sort ổn định. Không sửa A hoặc B. |
| `merge_v2(a, b)` | Hai danh sách đã xếp | Danh sách mới và số lần so sánh thời điểm; trộn trực tiếp bằng hai chỉ số. Không sửa A hoặc B. |
| `choose(which)` | Chuỗi `1` hoặc `2`, có thể có khoảng trắng hai đầu | Trả về hàm hợp nhất đã chọn. Giá trị khác báo `Giải pháp phải là 1 hoặc 2`. |
| `allocate(merged, stock_text)` | Danh sách hợp nhất và số hàng dạng chuỗi | Danh sách `(mã đơn, số nhận)` theo thứ tự ưu tiên. Giá trị không phải số nguyên từ 1 đến 100000 báo `Số hàng phải là số nguyên từ 1 đến 100000`. |
| `benchmark(sizes)` | Danh sách kích thước cần đo; mặc định 2000, 4000, 8000 | Danh sách `(n, ms giải pháp 1, ms giải pháp 2, phép so sánh 1, phép so sánh 2)`. |
| Menu 1 | Lựa chọn `1` | In đơn từ máy chủ A rồi máy chủ B. |
| Menu 2 | Lựa chọn `2`, sau đó `1` hoặc `2` | Đổi hàm hợp nhất đang dùng; lựa chọn sai in lỗi và menu tiếp tục. |
| Menu 3 | Lựa chọn `3` | In danh sách hợp nhất và dòng giải pháp, số đơn, số phép so sánh. |
| Menu 4 | Lựa chọn `4`, sau đó số hàng | In số sản phẩm từng đơn nhận và số đơn được giao. Khi kho hết giữa một đơn, đơn đó nhận phần còn lại rồi dừng. |
| Menu 5 | Lựa chọn `5` | In thời gian và số phép so sánh của hai giải pháp cho từng kích thước. |
| Menu 6 | Lựa chọn `6` | In `Tạm biệt!` rồi kết thúc. |

Trường hợp máy chủ rỗng, cả hai giải pháp vẫn trả về list mới. Nếu cả hai rỗng thì trả `([], 0)`. Khi không còn hàng, các đơn phía sau không được đưa vào kết quả phân bổ.

## 2. Luồng chương trình

```text
tạo danh sách đơn A và B
chọn giải pháp 2 làm mặc định
lặp:
    in menu và đọc chức năng
    nếu xem đơn: in lần lượt A và B
    nếu chọn giải pháp: kiểm tra 1 hoặc 2 rồi cập nhật hàm đang dùng
    nếu xem hợp nhất: gọi hàm đang dùng, in kết quả và số so sánh
    nếu phân bổ: đọc kho, hợp nhất, phân bổ lần lượt, in các đơn được giao
    nếu đo: chạy benchmark và in bảng
    nếu thoát: in lời chào và dừng
    nếu lựa chọn menu sai: báo lỗi và quay lại menu
```

## 3. Hai giải pháp hợp nhất

### Giải pháp 1: nối rồi Merge sort

Tạo list mới theo thứ tự `A + B`, sau đó chia đôi đệ quy và trộn các nửa đã xếp. Khi hai thời điểm bằng nhau, lấy phần tử bên trái trước. Tính ổn định của Merge sort giữ nguyên thứ tự ban đầu, nên đơn A đứng trước đơn B khi cùng thời điểm.

```text
Nối: A1(01), A4(03), A5(03), A8(07), B2(02), B3(03), B6(05), B7(06)
Kết quả: A1(01), B2(02), A4(03), A5(03), B3(03), B6(05), B7(06), A8(07)
```

Mã giả:

```text
merge_v1(A, B):
    rows = bản sao của A nối với bản sao của B
    merge_sort(rows):
        nếu rows có tối đa một phần tử: trả rows và 0
        chia rows thành nửa trái và nửa phải
        đệ quy xếp hai nửa và cộng số so sánh
        trộn hai nửa; mỗi lần so thời điểm thì tăng bộ đếm
        khi thời điểm bằng nhau, lấy nửa trái trước
        trả list mới và tổng số so sánh
    trả kết quả merge_sort(rows)
```

### Giải pháp 2: trộn hai danh sách đã xếp

Đặt một chỉ số ở đầu mỗi máy chủ. So sánh hai thời điểm hiện tại, thêm đơn sớm hơn vào kết quả rồi tăng chỉ số tương ứng. Nếu bằng nhau, thêm đơn A trước. Khi một máy chủ hết đơn, chép phần còn lại của máy chủ kia vào kết quả.

```text
merge_v2(A, B):
    i = 0, j = 0, result = list mới, comparisons = 0
    khi A và B đều còn đơn:
        tăng comparisons
        nếu thời điểm A[i] <= thời điểm B[j]: thêm A[i], tăng i
        ngược lại: thêm B[j], tăng j
    thêm phần còn lại của A và B
    trả result và comparisons
```

## 4. Số phép so sánh và độ phức tạp

Với tám đơn mẫu, giải pháp 1 so sánh 4 lần khi gộp các cặp đơn, 2 lần ở mỗi nửa bốn đơn, rồi 7 lần ở lượt cuối: tổng cộng `4 + 2 + 2 + 7 = 15`. Giải pháp 2 so sánh hai thời điểm hiện tại 7 lần rồi chép phần còn lại: tổng cộng 7.

Với `n` đơn tổng cộng, Merge sort dùng `O(n log n)` phép xử lý và bộ nhớ `O(n)`. Trộn hai list đã xếp dùng tối đa `n - 1` phép so sánh thời điểm khi cả hai list đều có đơn, thời gian `O(n)` và bộ nhớ `O(n)` cho list kết quả. Nếu một máy chủ rỗng, giải pháp 2 không cần so sánh thời điểm.

## 5. So sánh và số đo

Kết quả đo bằng chức năng 5 trên máy chạy bài (Python 3.12.4, Windows):

| n đơn | Giải pháp 1 (ms) | Giải pháp 2 (ms) | So sánh 1 | So sánh 2 |
| ---: | ---: | ---: | ---: | ---: |
| 2000 | 4.5 | 0.4 | 11795 | 1931 |
| 4000 | 7.5 | 0.7 | 25709 | 3981 |
| 8000 | 16.4 | 1.6 | 55445 | 7989 |

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
| --- | --- | --- |
| Tốc độ | `O(n log n)`; chậm hơn khi danh sách lớn. | `O(n)`; tận dụng hai list đã xếp nên nhanh hơn. |
| Bộ nhớ | `O(n)` cho các nửa và list kết quả của các lượt trộn. | `O(n)` cho list kết quả. |
| Độ dễ đọc | Thể hiện rõ cách chia và trộn của Merge sort. | Vòng lặp hai chỉ số ngắn và đi thẳng theo dữ liệu. |
| Dễ bảo trì | Có logic đệ quy và bước trộn cần giữ ổn định. | Ít trạng thái hơn; quy tắc thời điểm bằng nhau nằm ngay ở bước chọn đơn. |
| Phù hợp bối cảnh | Dùng khi dữ liệu đầu vào chưa được xếp. | Phù hợp nhất ở đây vì từng máy chủ đã gửi danh sách theo thời điểm. |

## 6. Lựa chọn

Nên dùng giải pháp 2 trong luồng flash sale này. Hai máy chủ đã đảm bảo danh sách của mình được xếp, vì vậy trộn tuyến tính tạo kết quả đúng mà không xếp lại toàn bộ dữ liệu. Giải pháp 1 vẫn hữu ích khi một nguồn gửi đơn chưa xếp hoặc khi cần hợp nhất các danh sách không đảm bảo thứ tự.
