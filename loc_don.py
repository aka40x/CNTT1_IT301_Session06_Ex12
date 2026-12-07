"""Dọn danh sách đơn cuối ngày của GrabMerchant: bỏ đơn hủy, giữ k đơn mới nhất."""
# Tóm tắt phân tích (chi tiết xem PHAN_TICH.md):
# - Bản cũ duyệt list và remove: bỏ sót đơn hủy liền nhau, mỗi remove tốn O(n) -> O(n^2).
# - Bản mới dùng hai chỉ số đọc/ghi, duyệt mỗi đơn một lần: O(n) thời gian, O(1) bộ nhớ phụ.
# - keep_last dời k đơn cuối lên đầu từ trái sang phải; nguồn luôn nằm sau đích nên không ghi đè.
# - Lệnh cắt đuôi `del orders[w:]` tốn O(số phần tử bị cắt) <= O(n), không đổi Big-O.


def is_cancelled(status):  # Có sẵn
    return status.strip().lower() == "cancelled"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy, giữ thứ tự; trả về số đơn đã xóa."""
    write_index = 0  # vị trí ghi tiếp theo của đơn được giữ
    for read_index in range(len(orders)):  # mỗi đơn chỉ được duyệt đúng một lần
        order = orders[read_index]
        if not is_cancelled(order[1]):
            orders[write_index] = order
            write_index += 1
    removed = len(orders) - write_index
    del orders[write_index:]  # cắt phần thừa ở đuôi một lần duy nhất
    return removed


def keep_last(orders, k):
    """Chỉ giữ tại chỗ k đơn cuối list; trả về số đơn đã bỏ."""
    total = len(orders)
    if k <= 0:
        del orders[:]
        return total
    if k >= total:
        return 0
    dropped = total - k
    # Dời đơn ở dropped + i về ô i. Nguồn (dropped + i) luôn > đích (i)
    # và đi từ trái sang phải nên không ghi đè đơn chưa kịp dời.
    for i in range(k):
        orders[i] = orders[dropped + i]
    del orders[k:]
    return dropped


def cleanup_message(orders, k):
    removed = remove_cancelled(orders)
    dropped = keep_last(orders, k)
    return f"Đã xóa {removed} đơn hủy, bỏ {dropped} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "),
              ("GF4", "DONE"), ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", orders is same)

    cancel_forms = ["CANCELLED", " cancelled ", "Cancelled"]
    big = [(f"GF{i}", cancel_forms[i // 3 % 3] if i % 3 == 1 else "DONE")
           for i in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])