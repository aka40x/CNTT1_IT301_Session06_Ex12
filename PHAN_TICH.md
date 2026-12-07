# PHÂN TÍCH BÀI 12 — DỌN DANH SÁCH ĐƠN GRABMERCHANT

## 1. Input / Output

Mỗi đơn là bộ `(mã: str, trạng thái: str)`. `orders` là `list` các đơn.

| Hàm | Input | Output thường | Bẫy |
|---|---|---|---|
| `remove_cancelled(orders)` | `list` đơn | `int` số đơn đã xóa; list chỉ còn đơn chưa hủy, giữ thứ tự | Hủy liền nhau: đếm đủ, không sót. Không hủy: trả 0, list giữ nguyên. Toàn hủy: trả n, list rỗng. Luôn sửa tại chỗ |
| `keep_last(orders, k)` | `list` đơn, `k: int` | `int` số đơn đã bỏ (n − k); list còn k đơn cuối | k ≥ n: trả 0, giữ nguyên. k ≤ 0: trả n, list rỗng |
| `cleanup_message(orders, k)` | `list` đơn, `k: int` | `str`: `Đã xóa X đơn hủy, bỏ Y đơn cũ, còn Z đơn.` | Kế thừa mọi bẫy ở trên; X, Y lấy từ giá trị trả về của hai hàm |
| `is_cancelled(status)` | `str` | `bool` (Có sẵn, giữ nguyên) | Chấp nhận `CANCELLED`, ` cancelled `, `Cancelled` |

## 2. Bản cũ: duyệt và `remove` (chạy tay)

Danh sách: `[GF1 DONE, GF2 CANC, GF3 CANC, GF4 DONE, GF5 PENDING, GF6 CANC, GF7 DONE]`.

| i | Đơn đang xét | Hành động | List sau bước |
|---|---|---|---|
| 0 | GF1 | giữ | GF1, GF2, GF3, GF4, GF5, GF6, GF7 |
| 1 | GF2 (hủy) | `remove` → dồn 5 phần tử sau | GF1, GF3, GF4, GF5, GF6, GF7 |
| 2 | **GF4** | GF3 đã trượt về ô 1 nên bị **nhảy qua**; giữ GF4 | không đổi |
| 3 | GF5 | giữ | không đổi |
| 4 | GF6 (hủy) | `remove` → dồn 1 phần tử sau | GF1, GF3, GF4, GF5, GF7 |
| 5 | (hết list) | dừng | GF1, GF3, GF4, GF5, GF7 |

- Vì sao sót: sau `remove`, phần tử kế tiếp trượt về đúng chỉ số vừa xét mà vòng `for` vẫn tăng chỉ số, nên đơn hủy liền sau (GF3) không bao giờ được kiểm tra. Kết quả: xóa 2 thay vì 3, còn sót GF3.
- Số tham chiếu phải dịch: 5 + 1 = **6** (chưa kể mỗi `remove` còn tìm lại từ đầu list).
- Tổng quát: mỗi `remove` tốn O(n) (tìm + dồn) và gọi tới O(n) lần → O(n²). Với 200.000 đơn là quá chậm.

## 3. Cách dọn một lượt (hai chỉ số)

Biến: `read_index` (duyệt mọi đơn, mỗi đơn đúng 1 lần) và `write_index` (vị trí ghi tiếp theo của đơn được giữ, luôn ≤ `read_index`).
Mỗi bước: nếu đơn ở `read_index` không hủy thì `orders[write_index] = đơn` rồi `write_index += 1`; đơn hủy thì bỏ qua. Vì ghi luôn ở sau hoặc bằng vị trí đọc nên không ghi đè đơn chưa duyệt. Cuối cùng `del orders[write_index:]` cắt phần thừa ở đuôi, `removed = n − write_index`.

Chạy tay: `[GF1, GF2C, GF3C, GF4, GF5, GF6C, GF7]`

| read | Đơn | write trước → sau | List (phần đầu) |
|---|---|---|---|
| 0 | GF1 | 0 → 1 | GF1, … |
| 1 | GF2 hủy | 1 | không đổi |
| 2 | GF3 hủy | 1 | không đổi |
| 3 | GF4 | 1 → 2 | GF1, GF4, … |
| 4 | GF5 | 2 → 3 | GF1, GF4, GF5, … |
| 5 | GF6 hủy | 3 | không đổi |
| 6 | GF7 | 3 → 4 | GF1, GF4, GF5, GF7, … |

`write_index = 4`, cắt đuôi `del orders[4:]`, `removed = 7 − 4 = 3` → `[GF1, GF4, GF5, GF7]`. Đơn hủy liền nhau (GF2, GF3) được xử lý đúng.

## 4. `keep_last` có ghi đè đơn chưa dời không?

Với n đơn, `dropped = n − k`. Dời `orders[i] = orders[dropped + i]` cho i = 0 … k−1, đi từ trái sang phải. Ô nguồn `dropped + i` luôn nằm sau ô đích `i` (khi `dropped ≥ 1`). Ô đích `i` chỉ bị ghi sau khi nó đã được dùng làm nguồn hoặc không còn là nguồn của bước nào về sau, vì các nguồn sau đều có chỉ số lớn hơn `dropped + i > i`. Do đó **không ghi đè** đơn chưa kịp dời. Ví dụ `[GF4, GF5, GF6, GF7]`, k = 3, dropped = 1: `o[0]=o[1]`, `o[1]=o[2]`, `o[2]=o[3]` rồi cắt đuôi → `[GF5, GF6, GF7]`.

Với kịch bản mẫu: `[GF1, GF4, GF5, GF7]`, k = 3 → `[GF4, GF5, GF7]`, bỏ 1.

## 5. Đề xuất `orders = [o for o in orders if not is_cancelled(o[1])]`

**Không đáp ứng** sửa tại chỗ. Câu lệnh tạo list mới rồi gán lại tên `orders` cục bộ trong hàm; biến ở ngoài hàm (màn hình, bộ đếm doanh thu) vẫn trỏ tới list cũ chưa được dọn. Kiểm chứng: `same = orders; f(orders); print(orders is same)` vẫn `True` nhưng `same` còn nguyên đơn hủy (list cũ không đổi), vì bên trong hàm tên `orders` bị trỏ sang list mới (`id` khác). Ngoài ra tốn O(n) bộ nhớ phụ. Có thể sửa tại chỗ bằng `orders[:] = [...]` nhưng vẫn tạo list phụ O(n); cách hai chỉ số chỉ dùng O(1).

## 6. Lệnh cắt đuôi

`del orders[write_index:]` xóa `n − write_index` phần tử cuối, mỗi phần tử O(1) (không phải dồn vì phía sau đã hết), tổng tốn O(số phần tử bị cắt) ≤ O(n). Vòng duyệt đã tốn Θ(n) nên cộng thêm O(n) vẫn là O(n); Big-O cả hàm không đổi. Quan trọng là chỉ cắt **một lần** thay vì xóa từng phần tử giữa list.

## 7. Bộ dữ liệu thử (kết quả mong đợi tính tay trước, đối chiếu kết quả chạy thật)

| # | Bẫy | Đầu vào | Mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | 1 | `[1 D, 2 C, 3 C, 4 D]`, `remove_cancelled` | trả 2, list `[1, 4]` | trả 2, `[1, 4]` ✔ |
| 2 | 2 | `[1 D, 2 PENDING]`, `remove_cancelled` | trả 0, list giữ nguyên | trả 0, giữ nguyên ✔ |
| 3 | 2 | `[1 Cancelled, 2 CANCELLED]`, `remove_cancelled` | trả 2, list `[]` | trả 2, `[]` ✔ |
| 4 | 3 | 2 đơn, `keep_last(…, 5)` và `keep_last(…, 2)` | trả 0, giữ nguyên | trả 0, giữ nguyên ✔ |
| 5 | 3 | 2 đơn, `keep_last(…, 0)` và `keep_last(…, -1)` | trả 2, list `[]` | trả 2, `[]` ✔ |
| 6 | 4 | `same = o`, gọi hai hàm | `o is same` là `True`, nội dung đã dọn | `True` ✔ |
| 7 | — | 7 đơn mẫu, `cleanup_message(o, 3)` | `Đã xóa 3 đơn hủy, bỏ 1 đơn cũ, còn 3 đơn.`, còn GF4, GF5, GF7 | khớp ✔ |
| 8 | 5 | 200.000 đơn, 1/3 hủy, k = 1000 | xóa 66667, bỏ 132333, còn 1000, đơn đầu GF198500 | khớp, chạy ≈ 0,1 s (< 1 s) ✔ |

`pytest -q`: 7 passed. `python loc_don.py` in đúng kịch bản chạy thử.

## 8. Độ phức tạp

n = số đơn, k = số đơn giữ lại.

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ (duyệt + `remove`) | O(n²) (còn sai kết quả) | O(1) |
| List comprehension (đề xuất) | O(n) | O(n), không sửa tại chỗ |
| `remove_cancelled` | O(n) | O(1) |
| `keep_last` | O(k) dời + O(n − k) cắt đuôi = O(n) | O(1) |
| `cleanup_message` | O(n) | O(1) |