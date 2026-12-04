"""
analysis.py - M2 Business Analysis.

Từ hồ sơ yêu cầu (M1) và kết quả đối chiếu sản phẩm (M3):
- đánh dấu các bước thủ công trong quy trình hiện tại
- chấm tác động và khả thi cho từng vấn đề, xếp vào ma trận 2x2

Tác động: dựa trên số giờ/tháng khách hàng nêu; vấn đề không có số giờ nhưng
gây mất tiền hoặc mất khách thì cho mức trung bình cao. Khả thi: dựa trên mức
Fit/Configure/Customize/Gap. Đây là cách chấm để mở đầu thảo luận với khách,
không thay cho đánh giá của đội giải pháp.
"""
from __future__ import annotations

import re

MANUAL = r"\btay\b|in ra|scan|qua email|excel|giấy|bằng mắt|thủ công|tổng hợp cuối"
LOSS = r"mất chiết khấu|bỏ lỡ|trả \d+ lô|bị trả|lọt tới khách|chấm hộ"
FEASIBILITY = {"Fit": 0.9, "Configure": 0.7, "Customize": 0.45, "Gap": 0.2}


def process_map(profile: dict) -> list[dict]:
    return [{"step": i, "text": s, "manual": bool(re.search(MANUAL, s.lower()))}
            for i, s in enumerate(profile["current_process"], 1)]


def quadrant(impact: float, feas: float) -> str:
    if impact >= 0.65:
        return "Làm trước" if feas >= 0.6 else "Cần POC để chắc"
    return "Làm kèm" if feas >= 0.6 else "Để sau"


def _linked_to_goal(text: str, goals: list[str]) -> bool:
    words = re.findall(r"[^\W\d_]+", text.lower())
    pairs = {f"{a} {b}" for a, b in zip(words, words[1:])}
    return any(p in g.lower() for g in goals for p in pairs)


def prioritize(mapping: dict, goals: list[str] | None = None) -> list[dict]:
    goals = goals or []
    pains = [r for r in mapping["rows"] if r["kind"] == "Vấn đề"]
    max_h = max((r["hours_per_month"] or 0 for r in pains), default=0) or 1
    out = []
    for r in pains:
        h = r["hours_per_month"]
        if h:
            impact = 0.4 + 0.6 * h / max_h
        elif re.search(LOSS, r["text"].lower()):
            impact = 0.7
        else:
            impact = 0.4
        if not h and _linked_to_goal(r["text"], goals):
            impact = min(1.0, impact + 0.2)
        feas = FEASIBILITY[r["fit"]]
        out.append({"id": r["id"], "text": r["text"], "product": r["product"], "fit": r["fit"],
                    "impact": round(impact, 2), "feasibility": feas, "quadrant": quadrant(impact, feas)})
    return sorted(out, key=lambda x: (-x["impact"] * x["feasibility"], x["id"]))


def analyze(profile: dict, mapping: dict) -> dict:
    steps = process_map(profile)
    return {
        "process": steps,
        "manual_steps": sum(s["manual"] for s in steps),
        "priorities": prioritize(mapping, profile["goals"]),
        "hours_reported": sum(p["hours_per_month"] or 0 for p in profile["pains"]),
    }
