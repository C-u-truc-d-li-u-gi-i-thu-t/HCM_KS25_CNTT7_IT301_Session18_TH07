"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    # Nối A trước B để tính ổn định giữ đơn A trước khi thời điểm bằng nhau.
    combined_orders = list(server_a) + list(server_b)

    def merge_sort(rows):
        if len(rows) <= 1:
            return list(rows), 0

        middle = len(rows) // 2
        left_rows, left_comparisons = merge_sort(rows[:middle])
        right_rows, right_comparisons = merge_sort(rows[middle:])

        merged_rows = []
        left_index = 0
        right_index = 0
        comparison_count = left_comparisons + right_comparisons

        while left_index < len(left_rows) and right_index < len(right_rows):
            comparison_count += 1

            # Lấy phía trái khi bằng nhau để phép trộn ổn định.
            if left_rows[left_index][0] <= right_rows[right_index][0]:
                merged_rows.append(left_rows[left_index])
                left_index += 1
            else:
                merged_rows.append(right_rows[right_index])
                right_index += 1

        merged_rows.extend(left_rows[left_index:])
        merged_rows.extend(right_rows[right_index:])

        return merged_rows, comparison_count

    return merge_sort(combined_orders)


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    merged_orders = []
    index_a = 0
    index_b = 0
    comparison_count = 0

    while index_a < len(server_a) and index_b < len(server_b):
        comparison_count += 1

        # Khi thời điểm bằng nhau, ưu tiên đơn A.
        if server_a[index_a][0] <= server_b[index_b][0]:
            merged_orders.append(server_a[index_a])
            index_a += 1
        else:
            merged_orders.append(server_b[index_b])
            index_b += 1

    merged_orders.extend(server_a[index_a:])
    merged_orders.extend(server_b[index_b:])

    return merged_orders, comparison_count


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    selected = which.strip()

    if selected == "1":
        return merge_v1

    if selected == "2":
        return merge_v2

    raise ValueError("Giải pháp phải là 1 hoặc 2")


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    cleaned_stock = stock_text.strip()

    if not cleaned_stock.isdigit():
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")

    remaining_stock = int(cleaned_stock)
    if remaining_stock < 1 or remaining_stock > 100000:
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")

    allocations = []

    for _, order_code, quantity in merged:
        if remaining_stock == 0:
            break

        received_quantity = quantity
        if received_quantity > remaining_stock:
            received_quantity = remaining_stock

        if received_quantity > 0:
            allocations.append((order_code, received_quantity))
            remaining_stock -= received_quantity

    return allocations


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    rng = random.Random(18)
    results = []

    for total_count in sizes:
        count_a = total_count // 2
        count_b = total_count - count_a
        server_a = make_fake_server(rng, count_a, "A")
        server_b = make_fake_server(rng, count_b, "B")

        start_time = timeit.default_timer()
        _, comparisons_v1 = merge_v1(server_a, server_b)
        elapsed_v1 = (timeit.default_timer() - start_time) * 1000

        start_time = timeit.default_timer()
        _, comparisons_v2 = merge_v2(server_a, server_b)
        elapsed_v2 = (timeit.default_timer() - start_time) * 1000

        results.append(
            (
                total_count,
                round(elapsed_v1, 1),
                round(elapsed_v2, 1),
                comparisons_v1,
                comparisons_v2,
            )
        )

    return results


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out
