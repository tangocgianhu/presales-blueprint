from pii_masking import mask_pii


def m(text):
    return mask_pii(text).text


def test_email():
    assert m("gửi giúp qua lan23@example.com nhé") == "gửi giúp qua [EMAIL] nhé"


def test_phone_formats():
    for p in ["0912345678", "0912 345 678", "0912.345.678", "+84912345678"]:
        assert m(f"SĐT {p}.") == "SĐT [SĐT]."


def test_cccd():
    assert m("chụp CCCD 001203004567 bị lỗi") == "chụp CCCD [CCCD] bị lỗi"


def test_stk_needs_context():
    assert m("STK 1903456789012 bị đọc sai") == "STK [STK] bị đọc sai"
    assert m("số tài khoản: 0123 456 789") == "số tài khoản: [STK]"


def test_money_not_masked():
    # Số tiền ngắn không phải PII, không được che
    assert m("hóa đơn 1.250.000 đồng") == "hóa đơn 1.250.000 đồng"
    assert m("cuộc gọi bị ngắt sau 30 giây lúc 9h") == "cuộc gọi bị ngắt sau 30 giây lúc 9h"


def test_name_after_honorific():
    assert m("khách chị Lê Thu Hà gọi tới") == "khách chị [TÊN] gọi tới"


def test_name_after_context_and_honorific():
    assert m("Người phụ trách: anh Vũ Minh Châu, 0918051543.") == "Người phụ trách: anh [TÊN], [SĐT]."


def test_name_keeps_following_word_spacing():
    assert m("khách anh Phạm Thu An chụp CCCD 071671552930") == "khách anh [TÊN] chụp CCCD [CCCD]"


def test_single_capital_word_not_masked():
    # "anh Nam" quá ngắn/mơ hồ -> giữ nguyên để tránh che nhầm (chấp nhận đánh đổi recall)
    assert m("em gửi anh Callbot mới") == "em gửi anh Callbot mới"


def test_address():
    out = m("ông Lê Ngọc Khánh ở số 198 Trần Duy Hưng, Hà Nội phản ánh.")
    assert out == "ông [TÊN] ở [ĐỊA_CHỈ] phản ánh."
    assert m("Địa chỉ: 12 Láng Hạ, Hà Nội.") == "Địa chỉ: [ĐỊA_CHỈ]."


def test_counts():
    res = mask_pii("chị Nguyễn Thị Lan, SĐT 0912345678, email lan@example.com")
    assert res.counts == {"TÊN": 1, "SĐT": 1, "EMAIL": 1}


def test_no_pii_unchanged():
    s = "Chatbot cần trả lời song ngữ Việt - Anh cho khách nước ngoài."
    assert m(s) == s
