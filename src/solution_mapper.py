"""
solution_mapper.py - M3 Solution Mapper.

Đối chiếu từng nhu cầu trong hồ sơ yêu cầu (vấn đề + mục tiêu) với danh mục
sản phẩm trong catalog/products.json, rồi xếp mỗi nhu cầu vào một mức:

    Fit        sản phẩm có sẵn đáp ứng, chỉ cần triển khai
    Configure  đáp ứng nhưng phải cấu hình hoặc tích hợp với hệ thống của khách
    Customize  khớp một phần, cần phát triển thêm hoặc làm rõ trong POC
    Gap        chưa thấy sản phẩm phù hợp, cần đối tác hoặc đưa vào lộ trình sản phẩm

Cách chấm: TF-IDF trên âm tiết và cặp âm tiết tiếng Việt, cộng điểm khi nhu cầu
chứa đúng cụm từ khóa của sản phẩm. Ngưỡng được chọn bằng tay trên 2 bộ ghi chú
mẫu, chưa hiệu chỉnh trên dữ liệu thật.

Cách dùng:
    python src/solution_mapper.py data/notes/minh_an.md
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "products.json"

FIT, CONFIGURE, CUSTOMIZE = 0.42, 0.28, 0.16
KEYWORD_BONUS, KEYWORD_CAP = 0.12, 0.36

STOPWORDS = set("""và của cho các những được có không là một trong với khi thì đã đang sẽ
mất bị hay rồi theo vào ra này đó lại tới đến từ để mỗi khoảng""".split())

LABELS = {"erp": "ERP", "crm": "CRM", "camera ip": "camera IP", "microsoft 365": "Microsoft 365"}

SYSTEM_HINTS = {
    "erp": r"\berp\b|sap|misa|kế toán",
    "microsoft 365": r"microsoft 365|office 365|outlook",
    "camera ip": r"camera",
    "crm": r"\bcrm\b",
}


def tokens(text: str) -> list[str]:
    words = [w for w in re.findall(r"[^\W\d_]+", text.lower()) if w not in STOPWORDS]
    return words + [f"{a}_{b}" for a, b in zip(words, words[1:])]


class Index:
    def __init__(self, products: list[dict]):
        self.products = products
        docs = [tokens(" ".join([p["name"], p["description"], " ".join(p["keywords"])])) for p in products]
        df = Counter(t for d in docs for t in set(d))
        n = len(docs)
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1 for t, c in df.items()}
        self.vecs = [self._vec(d) for d in docs]

    def _vec(self, toks: list[str]) -> dict:
        tf = Counter(toks)
        v = {t: c * self.idf.get(t, 0) for t, c in tf.items() if t in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {t: x / norm for t, x in v.items()}

    def score(self, text: str) -> list[tuple[float, dict, list[str]]]:
        q = self._vec(tokens(text))
        low = text.lower()
        out = []
        for p, v in zip(self.products, self.vecs):
            cos = sum(q.get(t, 0) * w for t, w in v.items())
            hits = [k for k in p["keywords"] if k in low]
            out.append((round(cos + min(KEYWORD_BONUS * len(hits), KEYWORD_CAP), 3), p, hits))
        return sorted(out, key=lambda x: -x[0])


def load_catalog() -> list[dict]:
    return json.loads(CATALOG.read_text(encoding="utf-8"))["products"]


def client_systems(profile: dict) -> set[str]:
    text = " ".join(profile.get("systems", [])).lower()
    return {k for k, pat in SYSTEM_HINTS.items() if re.search(pat, text)}


def classify(score: float, product: dict, profile: dict, hits: list[str] | None = None) -> tuple[str, list[str]]:
    notes = []
    if hits is not None and not hits and score >= CUSTOMIZE:
        # chỉ giống về chữ, không trúng từ khóa nghiệp vụ nào -> chưa đủ tin để nói là đáp ứng
        return "Customize", ["Khớp yếu, cần hỏi lại khách để làm rõ nhu cầu"]
    if score >= FIT:
        level = "Fit"
    elif score >= CONFIGURE:
        level = "Configure"
    elif score >= CUSTOMIZE:
        level = "Customize"
    else:
        return "Gap", ["Chưa thấy sản phẩm phù hợp trong danh mục, cần đối tác hoặc ghi nhận cho Product team"]

    shared = client_systems(profile) & set(product.get("integrations", []))
    if shared and level == "Fit":
        level = "Configure"
    if shared:
        notes.append("Cần tích hợp với " + ", ".join(LABELS.get(x, x) for x in sorted(shared)))

    for c in profile.get("constraints", []):
        onsite = c["type"] == "data_residency" and "ra khỏi" in c["text"].lower()
        if onsite and "hình ảnh" in c["text"].lower() and product["group"] != "Thị giác máy tính":
            continue
        if onsite:
            if not set(product["deployment"]) & {"on_prem", "edge"}:
                level = "Customize"
                notes.append("Ràng buộc dữ liệu tại chỗ, sản phẩm chỉ có bản cloud")
            else:
                notes.append("Triển khai tại chỗ (on-prem/edge)")
        elif c["type"] == "data_residency" and "cloud_vn" in product["deployment"]:
            notes.append("Lưu dữ liệu trên hạ tầng tại Việt Nam")
    return level, notes


def needs_from(profile: dict) -> list[dict]:
    needs = [{"id": f"P{i}", "kind": "Vấn đề", "text": p["text"], "hours_per_month": p["hours_per_month"]}
             for i, p in enumerate(profile["pains"], 1)]
    needs += [{"id": f"G{i}", "kind": "Mục tiêu", "text": g, "hours_per_month": None}
              for i, g in enumerate(profile["goals"], 1)]
    return needs


def map_solutions(profile: dict, products: list[dict] | None = None) -> dict:
    idx = Index(products or load_catalog())
    rows = []
    for need in needs_from(profile):
        ranked = idx.score(need["text"])
        best, product, hits = ranked[0]
        level, notes = classify(best, product, profile, hits)
        alt = ranked[1]
        rows.append({
            **need,
            "product": product["name"] if level != "Gap" else "",
            "product_id": product["id"] if level != "Gap" else "",
            "score": best,
            "matched_keywords": hits,
            "fit": level,
            "alternative": alt[1]["name"] if alt[0] >= CUSTOMIZE else "",
            "notes": notes,
        })

    bundle = []
    for r in rows:
        if r["product"] and r["product"] not in bundle:
            bundle.append(r["product"])
    types = {c["type"] for c in profile.get("constraints", [])}
    onsite = any("ra khỏi" in c["text"].lower() for c in profile.get("constraints", []))
    if "data_residency" in types and "it_capacity" in types and not onsite and "CMC Cloud" not in bundle:
        bundle.append("CMC Cloud")

    return {"client": profile["client"], "rows": rows, "bundle": bundle,
            "summary": dict(Counter(r["fit"] for r in rows))}


def roi_frame(profile: dict, mapping: dict, reduction: float = 0.5) -> dict:
    """Khung ROI: chỉ tính trên giờ công khách hàng tự nêu. `reduction` là GIẢ ĐỊNH, cần kiểm chứng trong POC."""
    cost = profile.get("hourly_cost_vnd")
    lines = []
    for r in mapping["rows"]:
        h = r["hours_per_month"]
        if not h:
            continue
        saved = h * reduction
        lines.append({"need": r["id"], "product": r["product"], "hours_per_month": h,
                      "hours_saved": saved,
                      "vnd_saved_per_month": int(saved * cost) if cost else None})
    monthly = sum(x["vnd_saved_per_month"] or 0 for x in lines)
    budget = profile.get("budget") or {}
    payback = None
    if monthly and budget.get("min_vnd"):
        payback = [round(budget["min_vnd"] / monthly, 1), round(budget["max_vnd"] / monthly, 1)]
    return {"reduction_assumption": reduction, "hourly_cost_vnd": cost, "lines": lines,
            "vnd_saved_per_month": monthly or None, "vnd_saved_per_year": monthly * 12 or None,
            "payback_months_range": payback,
            "not_counted": [r["text"] for r in mapping["rows"] if r["kind"] == "Vấn đề" and not r["hours_per_month"]]}


if __name__ == "__main__":
    from discovery import load_profile

    prof = load_profile(Path(sys.argv[1]).resolve())
    res = map_solutions(prof)
    for r in res["rows"]:
        print(f"{r['id']:<3} {r['fit']:<10} {r['score']:.2f}  {r['product']:<18} {r['text'][:70]}")
    print("Gói đề xuất:", ", ".join(res["bundle"]))
    print(json.dumps(roi_frame(prof, res), ensure_ascii=False, indent=2))
