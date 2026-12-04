from pathlib import Path

from discovery import extract_profile, follow_up_questions, parse_money, validate

NOTES = Path(__file__).resolve().parent.parent / "data" / "notes"


def profile(name="minh_an"):
    return extract_profile((NOTES / f"{name}.md").read_text(encoding="utf-8"))


def test_profile_matches_schema():
    for name in ("minh_an", "hung_phat"):
        assert validate(profile(name)) == []


def test_pii_removed_before_extraction():
    text = str(profile())
    assert "0912" not in text
    assert "vinh.lq@" not in text
    assert "Trần Thu Hà" not in text


def test_roles_and_decision_maker_kept():
    stakeholders = profile()["stakeholders"]
    assert [s["role"] for s in stakeholders] == ["Giám đốc Tài chính", "Trưởng phòng IT", "Trưởng phòng Mua hàng"]
    assert [s["decision_maker"] for s in stakeholders] == [True, False, False]


def test_hours_and_money():
    p = profile()
    assert [x["hours_per_month"] for x in p["pains"]] == [60, 120, None, None]
    assert p["budget"]["min_vnd"] == 800_000_000 and p["budget"]["max_vnd"] == 1_200_000_000
    assert p["hourly_cost_vnd"] == 150_000
    assert parse_money("khoảng 1,5 tỷ đồng") == [1_500_000_000]


def test_constraint_types():
    assert [c["type"] for c in profile()["constraints"]] == ["data_residency", "compliance", "it_capacity"]


def test_missing_fields_produce_questions():
    md = "# Ghi chú discovery – Công ty A\n\n## Vấn đề\n- Báo cáo cuối tháng làm thủ công\n"
    p = extract_profile(md)
    assert "budget" in p["completeness"]["missing"]
    qs = follow_up_questions(p)
    assert any("ngân sách" in q for q in qs)
    assert any("bao nhiêu giờ" in q for q in qs)


def test_schema_catches_bad_type():
    p = profile()
    p["pains"][0]["hours_per_month"] = "nhiều"
    assert validate(p)
