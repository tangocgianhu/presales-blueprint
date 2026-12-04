"""
pii_masking.py - Che dữ liệu cá nhân (PII) trong văn bản tiếng Việt.

Lấy lại từ dự án Client Pulse (github.com/tangocgianhu/client-pulse).
Trong Presales Blueprint, ghi chú họp discovery đi qua bước này trước khi
được trích xuất hoặc gửi tới bất kỳ mô hình ngôn ngữ nào.

Phiên bản prototype dùng luật (regex + heuristic tên người). Hướng nâng cấp:
kết hợp mô hình NER tiếng Việt để bắt tên/địa chỉ không có từ xưng hô đứng trước.

Các loại PII được che:
    [EMAIL]     địa chỉ email
    [CCCD]      số căn cước công dân 12 chữ số
    [STK]       số tài khoản ngân hàng (khi có ngữ cảnh "STK", "số tài khoản")
    [SĐT]       số điện thoại Việt Nam (0xxx / +84), chấp nhận dấu cách, dấu chấm
    [SỐ_ĐỊNH_DANH] chuỗi số dài 9-16 chữ số còn sót lại
    [ĐỊA_CHỈ]   phần sau từ khóa "địa chỉ" hoặc "ở số ..."
    [TÊN]       họ tên đứng sau từ xưng hô (anh, chị, ông, bà, khách hàng, họ tên...)

Cách dùng:
    python src/pii_masking.py "Chị Nguyễn Thị Lan, SĐT 0912 345 678"
    python src/pii_masking.py --csv data/sample_tickets.csv --out data/sample_tickets_masked.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------
# Mẫu regex
# ---------------------------------------------------------------------------
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

# CCCD: đúng 12 chữ số liền nhau, không dính chữ số khác
CCCD_RE = re.compile(r"(?<!\d)\d{12}(?!\d)")

# STK: cần ngữ cảnh để tránh che nhầm số tiền
STK_RE = re.compile(
    r"(?P<prefix>(?:số tài khoản|tài khoản|stk)\s*[:\-]?\s*)(?P<num>\d[\d .-]{6,20}\d)",
    re.IGNORECASE,
)

# SĐT Việt Nam: 0 hoặc +84 / 84, theo sau 9 chữ số, cho phép dấu cách/chấm/gạch
PHONE_RE = re.compile(r"(?<![\d\w])(?:\+?84|0)(?:[ .-]?\d){9}(?!\d)")

# Chuỗi số dài còn sót (mã khách hàng, số hợp đồng chứa thông tin định danh...)
LONG_NUM_RE = re.compile(r"(?<!\d)\d{9,16}(?!\d)")

ADDRESS_RE = re.compile(
    r"(?P<prefix>(?:địa chỉ|đ/c)\s*[:\-]?\s*|(?<=\bở )(?=số \d))(?P<addr>[^.;\n()]+?)(?=[.;\n)]|,? (?:phản ánh|gọi|báo)|$)",
    re.IGNORECASE,
)

# Từ xưng hô / ngữ cảnh đứng trước tên người
NAME_PREFIX = (
    r"(?:họ và tên|họ tên|tên khách hàng|khách hàng|kh|tên là|tên|đầu mối bên tôi|"
    r"người phụ trách|anh|chị|ông|bà|cô|chú|em)"
)
NAME_RE = re.compile(
    rf"(?P<prefix>\b{NAME_PREFIX}\s*[:\-]?\s+)(?P<cand>(?:[^\W\d_]+\s*){{1,5}})",
    re.IGNORECASE,
)

# Những từ viết hoa đầu câu nhưng không phải tên (tránh che nhầm)
NOT_NAME = {"SĐT", "CCCD", "STK", "OCR", "Callbot", "Chatbot", "eKYC", "CRM", "SĐT", "Việt", "Anh"}


@dataclass
class MaskResult:
    text: str
    counts: Counter = field(default_factory=Counter)


def _is_capitalized(word: str) -> bool:
    return word[:1].isupper() and not word.isupper() or (len(word) == 1 and word.isupper())


HONORIFICS = {"anh", "chị", "ông", "bà", "cô", "chú", "em"}
WORD_RE = re.compile(r"[^\W\d_]+")


def _mask_names(text: str, counts: Counter) -> str:
    def repl(m: re.Match) -> str:
        cand = m.group("cand")
        words = list(WORD_RE.finditer(cand))
        i = 0
        # Bỏ qua từ xưng hô viết thường đứng sau ngữ cảnh, vd "Người phụ trách: anh Vũ Minh Châu"
        while i < len(words) and words[i].group().lower() in HONORIFICS and words[i].group().islower():
            i += 1
        j = i
        while j < len(words) and _is_capitalized(words[j].group()) and words[j].group() not in NOT_NAME:
            j += 1
        # Cần ít nhất 2 từ viết hoa (họ + tên) mới coi là họ tên
        if j - i < 2:
            return m.group(0)
        counts["TÊN"] += 1
        start, end = words[i].start(), words[j - 1].end()
        return m.group("prefix") + cand[:start] + "[TÊN]" + cand[end:]

    return NAME_RE.sub(repl, text)


def mask_pii(text: str) -> MaskResult:
    """Che PII trong một đoạn văn bản. Trả về văn bản đã che và số lượng từng loại."""
    if not text:
        return MaskResult(text or "")
    counts: Counter = Counter()

    def sub(pattern: re.Pattern, label: str, s: str) -> str:
        def r(_m):
            counts[label] += 1
            return f"[{label}]"
        return pattern.sub(r, s)

    out = sub(EMAIL_RE, "EMAIL", text)

    def stk_repl(m: re.Match) -> str:
        counts["STK"] += 1
        return f"{m.group('prefix')}[STK]"
    out = STK_RE.sub(stk_repl, out)

    out = sub(CCCD_RE, "CCCD", out)
    out = sub(PHONE_RE, "SĐT", out)
    out = sub(LONG_NUM_RE, "SỐ_ĐỊNH_DANH", out)

    def addr_repl(m: re.Match) -> str:
        counts["ĐỊA_CHỈ"] += 1
        return f"{m.group('prefix')}[ĐỊA_CHỈ]"
    out = ADDRESS_RE.sub(addr_repl, out)

    out = _mask_names(out, counts)
    return MaskResult(out, counts)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def mask_csv(in_path: Path, out_path: Path, column: str = "raw_text") -> Counter:
    total: Counter = Counter()
    with in_path.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    if column not in fieldnames:
        raise SystemExit(f"Không tìm thấy cột '{column}' trong {in_path}")
    for row in rows:
        res = mask_pii(row[column])
        row["masked_text"] = res.text
        row["pii_found"] = ";".join(f"{k}:{v}" for k, v in sorted(res.counts.items()))
        total.update(res.counts)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames + ["masked_text", "pii_found"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Đã che PII cho {len(rows)} dòng -> {out_path}")
    for k, v in total.most_common():
        print(f"  {k:<14} {v}")
    return total


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Che dữ liệu cá nhân trong văn bản tiếng Việt")
    parser.add_argument("text", nargs="?", help="Đoạn văn bản cần che")
    parser.add_argument("--csv", type=Path, help="File CSV đầu vào")
    parser.add_argument("--out", type=Path, help="File CSV đầu ra")
    parser.add_argument("--column", default="raw_text", help="Tên cột chứa văn bản (mặc định: raw_text)")
    args = parser.parse_args(argv)

    if args.csv:
        out = args.out or args.csv.with_name(args.csv.stem + "_masked.csv")
        mask_csv(args.csv, out, args.column)
    elif args.text:
        res = mask_pii(args.text)
        print(res.text)
        if res.counts:
            print("PII:", dict(res.counts))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
