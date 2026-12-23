"""Chương trình menu dòng lệnh hợp nhất đơn flash sale Shopee. Chạy: python main.py"""
from flash_sale import make_servers, choose, allocate, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - FLASH SALE 10:00 =====")
    print("1. Xem đơn của hai máy chủ")
    print("2. Chọn giải pháp hợp nhất")
    print("3. Xem danh sách đơn hợp nhất")
    print("4. Phân bổ hàng")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_orders(rows):
    """Có sẵn. In từng dòng "1. 10:00:01 | SP10001 | 2 sp"."""
    for k, (time, code, quantity) in enumerate(rows, 1):
        print("%d. %s | %s | %d sp" % (k, time, code, quantity))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    server_a, server_b = make_servers()
    selected_number = "2"
    merge_function = choose(selected_number)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            print("Máy chủ A:")
            show_orders(server_a)
            print("Máy chủ B:")
            show_orders(server_b)

        elif choice == "2":
            print("1. Nối rồi Merge sort")
            print("2. Trộn hai danh sách đã xếp")
            raw_solution = input("Chọn giải pháp (1-2): ")

            try:
                merge_function = choose(raw_solution)
                selected_number = raw_solution.strip()
                print(f"Đang dùng giải pháp {selected_number}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            merged_orders, comparison_count = merge_function(
                server_a,
                server_b,
            )
            show_orders(merged_orders)
            print(
                f"Giải pháp {selected_number}: {len(merged_orders)} đơn, "
                f"{comparison_count} phép so sánh"
            )

        elif choice == "4":
            stock_text = input("Nhập số hàng trong kho: ")

            try:
                merged_orders, _ = merge_function(server_a, server_b)
                allocations = allocate(merged_orders, stock_text)

                for order_code, received_quantity in allocations:
                    print(f"{order_code} nhận {received_quantity} sp")

                print(f"Giao cho {len(allocations)} đơn")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "5":
            print(
                "n | giải pháp 1 (ms) | giải pháp 2 (ms) | "
                "so sánh 1 | so sánh 2"
            )

            for result in benchmark():
                total_count, time_v1, time_v2, comparisons_v1, comparisons_v2 = result
                print(
                    f"{total_count} | {time_v1:.1f} | {time_v2:.1f} | "
                    f"{comparisons_v1} | {comparisons_v2}"
                )

        elif choice == "6":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
