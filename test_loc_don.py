import time
from loc_don import remove_cancelled, keep_last, cleanup_message


def make(*pairs):
    return list(pairs)


def test_don_huy_lien_nhau():
    o = make(("1", "DONE"), ("2", "CANCELLED"), ("3", " cancelled "), ("4", "DONE"))
    assert remove_cancelled(o) == 2
    assert o == [("1", "DONE"), ("4", "DONE")]


def test_khong_huy_va_toan_huy():
    o = make(("1", "DONE"), ("2", "PENDING"))
    assert remove_cancelled(o) == 0 and len(o) == 2
    o = make(("1", "Cancelled"), ("2", "CANCELLED"))
    assert remove_cancelled(o) == 2 and o == []


def test_keep_last_binh_thuong():
    o = [(str(i), "DONE") for i in range(5)]
    assert keep_last(o, 2) == 3
    assert o == [("3", "DONE"), ("4", "DONE")]


def test_k_bien():
    o = [("1", "DONE"), ("2", "DONE")]
    assert keep_last(o, 2) == 0 and len(o) == 2
    assert keep_last(o, 5) == 0 and len(o) == 2
    assert keep_last(o, 0) == 2 and o == []
    o = [("1", "DONE"), ("2", "DONE")]
    assert keep_last(o, -1) == 2 and o == []


def test_sua_tai_cho():
    o = [("1", "CANCELLED"), ("2", "DONE")]
    same = o
    remove_cancelled(o)
    keep_last(o, 1)
    assert o is same and same == [("2", "DONE")]


def test_cleanup_message():
    o = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "),
         ("GF4", "DONE"), ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    assert cleanup_message(o, 3) == "Đã xóa 3 đơn hủy, bỏ 1 đơn cũ, còn 3 đơn."
    assert [x[0] for x in o] == ["GF4", "GF5", "GF7"]


def test_hieu_nang_200000_don():
    o = [(f"GF{i}", "CANCELLED" if i % 3 == 1 else "DONE") for i in range(200000)]
    start = time.perf_counter()
    msg = cleanup_message(o, 1000)
    assert time.perf_counter() - start < 1
    assert msg == "Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."
    assert o[0][0] == "GF198500"