#!/usr/bin/env python3
"""Deterministic validator for TSB story polish output.

Usage: python3 validate_polish.py <output.md>

Checks:
- bold spans: no bare numbers/punctuation-only spans; repeated bold entities
- numeric expressions outside backticks
- italics markers added
- backticks containing nonnumeric text

Exit 0 = PASS, 1 = FAIL.
"""

import re
import sys


def main(path: str) -> int:
    text = open(path, encoding="utf-8").read()
    fails = []

    bold_spans = [m.group(1).strip() for m in re.finditer(r"\*\*([^*]+)\*\*", text)]
    # bare numeric or punctuation-only bold spans
    for span in bold_spans:
        if re.fullmatch(r"[\d,.%$€£¥+\-–—/ ]+", span):
            fails.append(f"bare-number bold span: **{span}**")
        if re.fullmatch(r"[^\w]+", span):
            fails.append(f"punctuation-only bold span: **{span}**")
    # repeated bold entities
    counts = {}
    for span in bold_spans:
        counts[span] = counts.get(span, 0) + 1
    for span, n in counts.items():
        if n > 1 and not re.search(r"\d", span):
            fails.append(f"repeated bold entity ({n}x): **{span}**")

    # numeric expressions outside backticks (excluding bold entity spans with digits)
    bold_text = " ".join(bold_spans)
    outside = re.sub(r"`[^`]+`", "", text)
    outside = re.sub(r"\*\*[^*]+\*\*", "", outside)
    num_patterns = [
        r"\b\d[\d,.]*\b",
        r"\d+(?:\.\d+)?%",
        r"[$€£¥]\s?\d[\d,.]*(?:\s?(?:million|billion|trillion))?",
        r"\b\d+(?:-\d+)\b",
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:,\s*\d{4})?",
    ]
    for pat in num_patterns:
        for m in re.finditer(pat, outside):
            fails.append(f"numeric expression outside backticks: {m.group(0)}")

    # italics markers (single asterisk pairs or underscore pairs) added outside bold
    italic = re.findall(r"(?<!\*)\*(?!\*)[^*]+\*(?!\*)", text)
    italic += re.findall(r"(?<!_)_(?!_)[^_]+_(?!_)", text)
    if italic:
        fails.append(f"italics markers found: {len(italic)}")

    # nonnumeric backticks
    for m in re.finditer(r"`([^`]+)`", text):
        span = m.group(1).strip()
        if not re.search(r"\d", span):
            fails.append(f"nonnumeric backtick: `{span}`")

    print(f"bold_spans={len(bold_spans)} backticks={len(re.findall(r'`[^`]+`', text))}")
    if fails:
        print("FAIL")
        for f in fails[:20]:
            print("- " + f)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: validate_polish.py <output.md>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
