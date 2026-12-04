"""
discovery.py - M1 Discovery Assistant.

Đọc ghi chú họp discovery (markdown, viết theo mẫu trong data/question_bank.json),
che PII, rồi chuyển thành hồ sơ yêu cầu có cấu trúc theo
schemas/requirement_profile.schema.json.

Mặc định dùng luật: đọc theo tiêu đề mục và bắt các con số hay gặp
(giờ/tháng, ngân sách, chi phí giờ công). Nếu đặt biến môi trường PB_LLM_URL
thì gửi ghi chú ĐÃ CHE PII tới một endpoint tương thích OpenAI để trích xuất,
kết quả vẫn phải qua bước kiểm tra schema như bản luật.

Cách dùng:
    python src/discovery.py data/notes/minh_an.md
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

from pii_masking import mask_pii

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "requirement_profile.schema.json"
QUESTION_BANK = ROOT / "data" / "question_bank.json"
PROMPT_PATH = ROOT / "prompts" / "extract_requirements.md"

# tiêu đề mục trong ghi chú -> trường trong hồ sơ
SECTIONS = {
    "người tham gia": "stakeholders",
    "bối cảnh": "context",
    "hiện trạng quy trình": "current_process",
    "vấn đề": "pains",
    "mục tiêu": "goals",
    "hệ thống hiện có": "systems",
    "ràng buộc": "constraints",
    "ngân sách và thời gian": "budget_timeline",
    "câu hỏi còn mở": "open_questions",
}

REQUIRED = ["stakeholders", "current_process", "pains", "goals", "systems", "constraints", "budget", "timeline"]

HOURS_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*giờ\s*/\s*tháng", re.I)
MONEY_RE = re.compile(r"(\d+(?:[.,]\d+)*)\s*(tỷ|triệu|nghìn|đồng)", re.I)
DECIDER_RE = re.compile(r"quyết định", re.I)

CONSTRAINT_TYPES = [
    ("data_residency", r"lưu tại việt nam|trong nước|không được gửi ra|ra khỏi nhà máy"),
    ("compliance", r"luật|tuân thủ|nghị định|91/2025"),
    ("it_capacity", r"it chỉ có|không muốn tự vận hành|ít người"),
    ("downtime", r"không dừng|dừng dây chuyền"),
]


def _num(s: str) -> float:
    # "1,2" -> 1.2 ; "3.500" -> 3500 ; "150.000" -> 150000
    if "," in s:
        return float(s.replace(".", "").replace(",", "."))
    parts = s.split(".")
    if len(parts) > 1 and all(len(p) == 3 for p in parts[1:]):
        return float("".join(parts))
    return float(s)


def parse_money(text: str) -> list[int]:
    unit = {"tỷ": 1e9, "triệu": 1e6, "nghìn": 1e3, "đồng": 1}
    return [int(_num(n) * unit[u.lower()]) for n, u in MONEY_RE.findall(text)]


def split_sections(md: str) -> tuple[str, dict[str, list[str]], list[str]]:
    title, current, out, header = "", None, {}, []
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("# "):
            title = s[2:].strip()
        elif s.startswith("## "):
            current = SECTIONS.get(s[3:].strip().lower())
            if current:
                out.setdefault(current, [])
        elif s.startswith("- ") and current:
            out[current].append(s[2:].strip())
        elif s and current is None:
            header.append(s)
    return title, out, header


def _stakeholder(item: str) -> dict:
    name, _, rest = item.partition("–")
    role = rest.split(".")[0].strip() if rest else item
    return {
        "name": name.strip(),
        "role": role.split(",")[0].strip(),
        "decision_maker": bool(DECIDER_RE.search(rest)),
    }


def _constraint(item: str) -> dict:
    low = item.lower()
    kind = next((k for k, pat in CONSTRAINT_TYPES if re.search(pat, low)), "other")
    return {"text": item, "type": kind}


def extract_profile(md: str, source: str = "") -> dict:
    masked = mask_pii(md)
    title, sec, header = split_sections(masked.text)
    client = title.split("–", 1)[-1].strip() if "–" in title else title

    date = ""
    for h in header:
        m = re.search(r"Ngày họp:\s*([\d/]+)", h)
        if m:
            date = m.group(1)

    budget_lines, timeline, hourly = [], [], None
    for item in sec.get("budget_timeline", []):
        low = item.lower()
        if "/giờ" in low.replace(" ", ""):
            vals = parse_money(item)
            hourly = vals[0] if vals else None
        elif "ngân sách" in low:
            budget_lines.append(item)
        else:
            timeline.append(item)

    budget = None
    if budget_lines:
        vals = [v for line in budget_lines for v in parse_money(line)]
        budget = {"text": "; ".join(budget_lines),
                  "min_vnd": min(vals) if vals else None,
                  "max_vnd": max(vals) if vals else None}

    pains = []
    for item in sec.get("pains", []):
        m = HOURS_RE.search(item)
        pains.append({"text": item, "hours_per_month": _num(m.group(1)) if m else None})

    profile = {
        "client": client,
        "meeting_date": date,
        "source": source,
        "stakeholders": [_stakeholder(s) for s in sec.get("stakeholders", [])],
        "context": sec.get("context", []),
        "current_process": sec.get("current_process", []),
        "pains": pains,
        "goals": sec.get("goals", []),
        "systems": sec.get("systems", []),
        "constraints": [_constraint(c) for c in sec.get("constraints", [])],
        "budget": budget,
        "hourly_cost_vnd": hourly,
        "timeline": timeline,
        "open_questions": sec.get("open_questions", []),
        "pii_masked": dict(masked.counts),
    }
    profile["completeness"] = completeness(profile)
    return profile


def completeness(profile: dict) -> dict:
    missing = [k for k in REQUIRED if not profile.get(k)]
    if not any(s.get("decision_maker") for s in profile.get("stakeholders", [])):
        missing.append("decision_maker")
    total = len(REQUIRED) + 1
    return {"filled": total - len(missing), "required": total, "missing": missing}


def follow_up_questions(profile: dict) -> list[str]:
    """Gợi ý câu hỏi cho buổi họp sau, dựa trên các trường còn thiếu."""
    bank = json.loads(QUESTION_BANK.read_text(encoding="utf-8"))["by_field"]
    out = []
    for field in profile["completeness"]["missing"]:
        out.extend(bank.get(field, []))
    for p in profile["pains"]:
        if p["hours_per_month"] is None:
            out.append(f"Vấn đề \"{p['text'][:60]}…\" tốn bao nhiêu giờ hoặc bao nhiêu tiền mỗi tháng?")
    return out


# ---------------------------------------------------------------------------
# Kiểm tra schema (chỉ những gì cần, để không phụ thuộc thư viện jsonschema)
# ---------------------------------------------------------------------------
_TYPES = {"string": str, "array": list, "object": dict, "boolean": bool,
          "integer": int, "number": (int, float), "null": type(None)}


def validate(obj, schema: dict | None = None, path: str = "$") -> list[str]:
    schema = schema or json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = []
    types = schema.get("type")
    if types:
        types = types if isinstance(types, list) else [types]
        ok = any(isinstance(obj, _TYPES[t]) and not (t in ("integer", "number") and isinstance(obj, bool))
                 for t in types)
        if not ok:
            return [f"{path}: cần kiểu {types}, nhận {type(obj).__name__}"]
    if isinstance(obj, dict):
        for k in schema.get("required", []):
            if k not in obj:
                errors.append(f"{path}: thiếu trường '{k}'")
        for k, sub in schema.get("properties", {}).items():
            if k in obj:
                errors += validate(obj[k], sub, f"{path}.{k}")
        if "enum" in schema and obj not in schema["enum"]:
            errors.append(f"{path}: giá trị ngoài danh sách cho phép")
    elif isinstance(obj, list) and "items" in schema:
        for i, item in enumerate(obj):
            errors += validate(item, schema["items"], f"{path}[{i}]")
    elif "enum" in schema and obj not in schema["enum"]:
        errors.append(f"{path}: '{obj}' không thuộc {schema['enum']}")
    return errors


# ---------------------------------------------------------------------------
# Tùy chọn: trích xuất bằng LLM
# ---------------------------------------------------------------------------
def llm_extract(md: str, source: str = "") -> dict:
    url, key = os.environ["PB_LLM_URL"], os.environ.get("PB_LLM_KEY", "")
    model = os.environ.get("PB_LLM_MODEL", "gpt-4o-mini")
    masked = mask_pii(md)
    body = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": PROMPT_PATH.read_text(encoding="utf-8")},
            {"role": "user", "content": masked.text},
        ],
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        content = json.loads(r.read())["choices"][0]["message"]["content"]
    profile = json.loads(content)
    profile.update(source=source, pii_masked=dict(masked.counts))
    profile["completeness"] = completeness(profile)
    errors = validate(profile)
    if errors:
        raise ValueError("Kết quả LLM không khớp schema:\n" + "\n".join(errors))
    return profile


def load_profile(path: Path) -> dict:
    md = path.read_text(encoding="utf-8")
    if os.environ.get("PB_LLM_URL"):
        return llm_extract(md, str(path.relative_to(ROOT)))
    return extract_profile(md, str(path.relative_to(ROOT)))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Cách dùng: python src/discovery.py data/notes/<file>.md")
    prof = load_profile(Path(sys.argv[1]).resolve())
    errs = validate(prof)
    print(json.dumps(prof, ensure_ascii=False, indent=2))
    print("Schema:", "hợp lệ" if not errs else errs, file=sys.stderr)
