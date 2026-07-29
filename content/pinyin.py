#!/usr/bin/env python3
"""Convert Chinese characters to pinyin with tone marks, one block per paragraph."""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Try pypinyin, fall back gracefully
try:
    from pypinyin import lazy_pinyin, Style
except ImportError:
    print("ERROR: pypinyin not installed. Run: pip install pypinyin", file=sys.stderr)
    sys.exit(1)


def zh_to_pinyin_block(text: str) -> str:
    """
    Convert a Chinese string to a pinyin block:
    each character's pinyin is space-separated, sentences separated by newlines.
    Non-Chinese characters are passed through as-is.
    """
    lines = []
    current: list[str] = []

    for ch in text:
        if ch.isspace():
            if current:
                lines.append(" ".join(current))
                current = []
            # preserve newlines in source
            if ch == "\n":
                lines.append("")
        elif "\u4e00" <= ch <= "\u9fff":  # CJK Unified Ideographs
            py = lazy_pinyin(ch, style=Style.TONE)[0]
            current.append(py)
        else:
            # punctuation or latin — glue to previous word with space
            if current:
                current.append(ch)
            else:
                lines.append(ch)

    if current:
        lines.append(" ".join(current))

    return "\n".join(lines)


def process_beats(input_path: Path, output_path: Path) -> None:
    data = json.loads(input_path.read_text(encoding="utf-8"))

    for beat in data["beats"]:
        if "zh" in beat:
            beat["pinyin"] = zh_to_pinyin_block(beat["zh"])

    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"✅  Pinyin written → {output_path}")


if __name__ == "__main__":
    base = Path(__file__).parent
    process_beats(
        base / "beats_raw.json",
        base / "beats.json",
    )
