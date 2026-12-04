"""
run_pipeline.py - chạy M1 -> M3 -> M2 -> M4/M5 cho một hoặc nhiều ghi chú discovery.

Cách dùng:
    python src/run_pipeline.py                      # chạy mọi file trong data/notes/
    python src/run_pipeline.py data/notes/minh_an.md
    python src/run_pipeline.py --reduction 0.3      # đổi giả định % giảm thời gian
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from analysis import analyze
from briefs import business_brief, demo_script, it_brief, poc_plan
from discovery import follow_up_questions, load_profile, validate
from solution_mapper import map_solutions, roi_frame

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "data" / "notes"
OUT = ROOT / "outputs"


def run(note: Path, reduction: float = 0.5) -> dict:
    profile = load_profile(note)
    errors = validate(profile)
    if errors:
        raise SystemExit(f"{note.name}: hồ sơ không hợp lệ\n" + "\n".join(errors))
    mapping = map_solutions(profile)
    result = analyze(profile, mapping)
    roi = roi_frame(profile, mapping, reduction)

    out = OUT / note.stem
    out.mkdir(parents=True, exist_ok=True)
    (out / "profile.json").write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out / "fit_gap.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "loai", "nhu_cau", "san_pham", "muc_dap_ung", "diem", "ghi_chu"])
        for r in mapping["rows"]:
            w.writerow([r["id"], r["kind"], r["text"], r["product"], r["fit"], r["score"], "; ".join(r["notes"])])
    (out / "business_brief.md").write_text(business_brief(profile, mapping, result, roi), encoding="utf-8")
    (out / "it_brief.md").write_text(it_brief(profile, mapping), encoding="utf-8")
    (out / "demo_script.md").write_text(demo_script(profile, mapping, result), encoding="utf-8")
    (out / "poc_plan.md").write_text(poc_plan(profile, mapping, result), encoding="utf-8")

    bundle = {"profile": profile, "mapping": mapping, "analysis": result, "roi": roi,
              "follow_up": follow_up_questions(profile)}
    (out / "result.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")

    c = profile["completeness"]
    print(f"{note.name}: hồ sơ {c['filled']}/{c['required']} trường, PII đã che {sum(profile['pii_masked'].values())}, "
          f"{len(mapping['rows'])} nhu cầu {mapping['summary']} -> {out.relative_to(ROOT)}/")
    return bundle


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("notes", nargs="*", type=Path)
    ap.add_argument("--reduction", type=float, default=0.5, help="giả định %% giảm thời gian xử lý, mặc định 0.5")
    args = ap.parse_args()
    for n in args.notes or sorted(NOTES.glob("*.md")):
        run(n.resolve(), args.reduction)


if __name__ == "__main__":
    main()
