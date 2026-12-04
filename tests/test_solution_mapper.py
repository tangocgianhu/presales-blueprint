from pathlib import Path

from analysis import analyze
from discovery import extract_profile
from solution_mapper import map_solutions, roi_frame

NOTES = Path(__file__).resolve().parent.parent / "data" / "notes"


def run(name):
    p = extract_profile((NOTES / f"{name}.md").read_text(encoding="utf-8"))
    return p, map_solutions(p)


def products(mapping):
    return {r["id"]: r["product"] for r in mapping["rows"]}


def test_contract_case():
    _, m = run("minh_an")
    got = products(m)
    assert got["P1"] == "C-Contract"
    assert got["P2"] == "C-Invoice"
    assert got["P4"] == "C-Sign"
    assert "CMC Cloud" in m["bundle"]


def test_factory_case_stays_on_site():
    _, m = run("hung_phat")
    got = products(m)
    assert got["P1"] == "CMC AI Vision"
    assert got["P3"] == "CIVAMS"
    assert "CMC Cloud" not in m["bundle"]
    vision = next(r for r in m["rows"] if r["id"] == "P1")
    assert any("tại chỗ" in n for n in vision["notes"])


def test_integration_downgrades_fit_to_configure():
    _, m = run("minh_an")
    invoice = next(r for r in m["rows"] if r["id"] == "P2")
    assert invoice["fit"] == "Configure"
    assert any("ERP" in n for n in invoice["notes"])


def _single(text):
    p = {"client": "X", "pains": [{"text": text, "hours_per_month": None}],
         "goals": [], "systems": [], "constraints": []}
    return map_solutions(p)["rows"][0]


def test_unrelated_need_is_gap():
    assert _single("Cần mở rộng thị trường xuất khẩu sang Nhật")["fit"] == "Gap"


def test_word_overlap_without_keyword_is_not_a_fit():
    # "nhân viên" trùng chữ với CeHR nhưng nhu cầu không liên quan
    assert _single("Muốn tổ chức tiệc tất niên cho nhân viên")["fit"] == "Customize"


def test_roi_only_counts_reported_hours():
    p, m = run("minh_an")
    roi = roi_frame(p, m, reduction=0.5)
    assert roi["vnd_saved_per_month"] == (60 + 120) * 0.5 * 150_000
    assert len(roi["not_counted"]) == 2


def test_priorities():
    p, m = run("minh_an")
    pr = analyze(p, m)["priorities"]
    assert pr[0]["id"] == "P2" and pr[0]["quadrant"] == "Làm trước"
    assert next(x for x in pr if x["id"] == "P4")["quadrant"] == "Làm kèm"
