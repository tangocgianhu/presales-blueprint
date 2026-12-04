"""
briefs.py - M4 Tech Explainer và M5 Demo & POC Planner.

Sinh 4 tài liệu markdown từ kết quả M1-M3:
    business_brief.md   cho người quyết định ngân sách
    it_brief.md         cho IT của khách hàng
    demo_script.md      kịch bản demo theo từng người tham gia
    poc_plan.md         kế hoạch POC 4 tuần kèm tiêu chí thành công

Tài liệu là bản nháp để consultant sửa, không gửi thẳng cho khách.
"""
from __future__ import annotations

DRAFT = "_Bản nháp sinh tự động từ ghi chú discovery. Consultant cần rà lại trước khi gửi khách hàng._\n"


def vnd(x: float | None) -> str:
    if x is None:
        return "chưa có số liệu"
    if x >= 1e9:
        return f"{x / 1e9:.2f}".rstrip("0").rstrip(".").replace(".", ",") + " tỷ đồng"
    return f"{x / 1e6:.1f}".rstrip("0").rstrip(".").replace(".", ",") + " triệu đồng"


def short(text: str, n: int = 60) -> str:
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0] + "…"


def _decider(profile: dict) -> str:
    d = [s["role"] for s in profile["stakeholders"] if s["decision_maker"]]
    return d[0] if d else "người quyết định ngân sách"


def business_brief(profile: dict, mapping: dict, analysis: dict, roi: dict) -> str:
    top = [p for p in analysis["priorities"] if p["quadrant"] == "Làm trước"]
    lines = [f"# {profile['client']}: đề xuất hướng giải pháp", "", DRAFT,
             f"Người đọc: {_decider(profile)}", "",
             "## Điều chúng tôi nghe được", ""]
    lines += [f"- {p['text']}" for p in profile["pains"]]
    lines += ["", "## Hướng giải pháp", "",
              f"Gói đề xuất gồm: {', '.join(mapping['bundle'])}.", ""]
    if top:
        lines += ["Nên làm trước:", ""]
        lines += [f"- {p['text']} → {p['product']}" for p in top]
    lines += ["", "## Giá trị dự kiến", ""]
    if roi["vnd_saved_per_month"]:
        lines += [f"Chỉ tính phần giờ công anh/chị đã nêu, với giả định giảm {int(roi['reduction_assumption'] * 100)}% thời gian xử lý:", ""]
        lines += [f"- {l['product']}: {l['hours_saved']:g} giờ/tháng, khoảng {vnd(l['vnd_saved_per_month'])}/tháng"
                  for l in roi["lines"]]
        lines += ["", f"Tổng: khoảng {vnd(roi['vnd_saved_per_year'])}/năm."]
        if roi["payback_months_range"]:
            lo, hi = roi["payback_months_range"]
            lo, hi = (str(x).replace(".", ",") for x in (lo, hi))
            lines += ["", f"Nếu chỉ dựa trên giờ công, ngân sách dự kiến cần {lo} đến {hi} tháng để hoàn vốn. "
                          "Con số này chưa gồm các khoản dưới đây, cần cùng anh/chị lượng hóa thêm trong POC:", ""]
    lines += [f"- {t}" for t in roi["not_counted"]]
    lines += ["", "Tỷ lệ giảm thời gian là giả định để thảo luận, sẽ được đo lại trong POC.", "",
              "## Bước tiếp theo", "", "- Thống nhất phạm vi POC 4 tuần (xem poc_plan.md)",
              "- Buổi làm việc kỹ thuật với IT (xem it_brief.md)"]
    return "\n".join(lines) + "\n"


def it_brief(profile: dict, mapping: dict) -> str:
    lines = [f"# {profile['client']}: ghi chú kỹ thuật cho IT", "", DRAFT,
             "## Thành phần dự kiến", "", "| Nhu cầu | Sản phẩm | Mức đáp ứng | Ghi chú |", "| --- | --- | --- | --- |"]
    for r in mapping["rows"]:
        lines.append(f"| {r['id']} {short(r['text'])} | {r['product'] or '-'} | {r['fit']} | {'; '.join(r['notes']) or '-'} |")
    lines += ["", "## Hệ thống hiện có cần tích hợp", ""] + [f"- {s}" for s in profile["systems"]]
    lines += ["", "## Ràng buộc và cách đáp ứng", ""]
    for c in profile["constraints"]:
        how = {
            "data_residency": "Chọn phương án lưu trữ tại Việt Nam hoặc triển khai tại chỗ; xác nhận vị trí trung tâm dữ liệu trong hợp đồng.",
            "compliance": "Che dữ liệu cá nhân trước khi xử lý bằng AI, ghi nhật ký truy cập, thống nhất văn bản đồng ý và quy trình xử lý yêu cầu của chủ thể dữ liệu.",
            "it_capacity": "Ưu tiên dịch vụ quản lý sẵn (managed), CMC vận hành hạ tầng, IT khách hàng chỉ quản trị người dùng.",
            "downtime": "Lắp đặt ngoài giờ sản xuất hoặc làm song song, có phương án quay lại cách cũ.",
        }.get(c["type"], "Cần làm rõ thêm.")
        lines.append(f"- **{c['text']}**: {how}")
    lines += ["", "## Câu hỏi kỹ thuật cần trả lời trước POC", "",
              "- Phương thức tích hợp với từng hệ thống ở trên (API, file, kết nối trực tiếp CSDL)?",
              "- Dữ liệu mẫu nào được phép dùng cho POC, đã che dữ liệu cá nhân chưa?",
              "- Ai bên khách hàng là đầu mối kỹ thuật trong 4 tuần POC?"]
    lines += [f"- {q}" for q in profile["open_questions"]]
    return "\n".join(lines) + "\n"


def demo_script(profile: dict, mapping: dict, analysis: dict) -> str:
    top = analysis["priorities"][:2]
    lines = [f"# Kịch bản demo: {profile['client']}", "", DRAFT,
             "Thời lượng: 30 phút. Dùng dữ liệu mẫu giống thật của khách hàng, không dùng dữ liệu demo chung.", "",
             "| Phút | Nội dung | Cho ai |", "| --- | --- | --- |",
             "| 0-3 | Nhắc lại 2-3 vấn đề khách đã nêu, xác nhận vẫn đúng | Tất cả |"]
    t = 3
    for p in top:
        lines.append(f"| {t}-{t + 8} | {p['product']}: diễn lại đúng tình huống \"{short(p['text'], 50)}\" trước và sau | Người dùng chính |")
        t += 8
    lines += [f"| {t}-{t + 5} | Kiến trúc, nơi lưu dữ liệu, cách tích hợp | Trưởng phòng IT |",
              f"| {t + 5}-{t + 9} | Giá trị dự kiến và cách đo trong POC | {_decider(profile)} |",
              f"| {t + 9}-30 | Hỏi đáp, chốt phạm vi POC | Tất cả |", "",
              "## Câu hỏi nên hỏi trong buổi demo", ""]
    for s in profile["stakeholders"]:
        lines.append(f"- {s['role']}: điều gì phải thấy được sau POC để anh/chị đồng ý triển khai?")
    return "\n".join(lines) + "\n"


def poc_plan(profile: dict, mapping: dict, analysis: dict) -> str:
    scope = [p for p in analysis["priorities"] if p["quadrant"] in ("Làm trước", "Cần POC để chắc")][:3]
    lines = [f"# Kế hoạch POC 4 tuần: {profile['client']}", "", DRAFT, "## Phạm vi", ""]
    lines += [f"- {p['text']} ({p['product']}, {p['fit']})" for p in scope]
    lines += ["", "## Tiêu chí thành công", "", "| Mục tiêu khách hàng nêu | Cách đo trong POC |", "| --- | --- |"]
    for g in profile["goals"]:
        lines.append(f"| {g} | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |")
    lines += ["", "## Lịch", "",
              "| Tuần | Việc | Đầu ra |", "| --- | --- | --- |",
              "| 1 | Đo số liệu hiện tại, chuẩn bị dữ liệu mẫu đã che PII, cấu hình môi trường | Số liệu nền |",
              "| 2 | Cấu hình sản phẩm và tích hợp tối thiểu | Môi trường chạy thử |",
              "| 3 | Người dùng chính dùng thật trên phạm vi nhỏ | Nhật ký sử dụng, góp ý |",
              "| 4 | Đo lại, so với số liệu nền, họp tổng kết | Báo cáo POC, đề xuất triển khai |",
              "", "## Điều kiện dừng", "",
              "- Không đạt tiêu chí thành công nào sau tuần 4",
              "- Dữ liệu mẫu không đủ để đo"]
    return "\n".join(lines) + "\n"
