"""
Nhúng kết quả trong outputs/ vào demo/template.html -> demo/index.html.

Chạy sau run_pipeline.py:
    python src/build_demo.py
"""
import json
from pathlib import Path

from pii_masking import mask_pii

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "demo" / "template.html"
OUT = ROOT / "demo" / "index.html"
DOCS = ["business_brief", "it_brief", "demo_script", "poc_plan"]


def main():
    cases = []
    for note in sorted((ROOT / "data" / "notes").glob("*.md"), key=lambda n: (n.stem != "minh_an", n.stem)):
        folder = ROOT / "outputs" / note.stem
        result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
        result["id"] = note.stem
        result["masked_note"] = mask_pii(note.read_text(encoding="utf-8")).text
        result["docs"] = {d: (folder / f"{d}.md").read_text(encoding="utf-8") for d in DOCS}
        cases.append(result)
    catalog = json.loads((ROOT / "catalog" / "products.json").read_text(encoding="utf-8"))["products"]
    data = json.dumps({"cases": cases, "catalog": catalog}, ensure_ascii=False).replace("</", "<\\/")
    OUT.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", data), encoding="utf-8")
    print(f"Đã nhúng {len(cases)} hồ sơ -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
