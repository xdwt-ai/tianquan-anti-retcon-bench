"""Deterministic hygiene and consistency-adjacent metrics for chapter prose."""

from __future__ import annotations

import re
from typing import Any

CJK_PATTERN = re.compile(r"[\u4e00-\u9fff]")

MODERN_ANACHRONISMS: tuple[str, ...] = (
    "尼龙",
    "塑料",
    "手机",
    "电脑",
    "微信",
    "互联网",
    "汽车",
    "电池",
    "钢筋",
    "水泥",
    "玻璃杯",
    "不锈钢",
    "拉链",
    "霓虹",
    "电视",
)

AI_CLICHES: tuple[str, ...] = (
    "眼神一凝",
    "嘴角勾起",
    "不易察觉的弧度",
    "空气仿佛凝固",
    "命运的齿轮",
    "内心深处",
    "不禁",
    "微微一愣",
    "瞳孔骤缩",
    "恐怖如斯",
    "丝毫没有",
    "仿佛时间静止",
)

# High-confidence Traditional Chinese characters calibrated against Simplified corpora
TRADITIONAL_CHARS: tuple[str, ...] = (
    "這", "為", "個", "來", "說", "們", "與", "時", "後", "會",
    "學", "國", "點", "過", "對", "裏", "動", "發", "開", "關",
    "長", "門", "問", "間", "見", "覺", "記", "話", "該", "讓",
    "認", "識", "語", "讀", "調", "誰", "課", "變", "論", "證",
    "請", "轉", "輕", "輪", "輸", "還", "進", "遠", "選", "遺",
    "難", "體", "髮", "鬥", "鬧", "鬱", "鬼", "魂", "魔", "魚",
)
# Exclude characters identical in Simplified Chinese (e.g., 鬼, 魂, 魔, 鱼->魚).
_IDENTICAL_OR_INVALID = {"鬼", "魂", "魔"}
TRADITIONAL_CHECK_SET: tuple[str, ...] = tuple(
    ch for ch in TRADITIONAL_CHARS if ch not in _IDENTICAL_OR_INVALID
)

ENGLISH_TOKEN_PATTERN = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]{2,}(?![A-Za-z0-9_])")
FORMAT_LEAK_PATTERNS: tuple[str, ...] = (
    "</context>",
    "<context>",
    "<system>",
    "</system>",
    "[INST]",
    "[/INST]",
    "<|im_start|>",
    "<|im_end|>",
)


def extract_body(markdown_text: str) -> str:
    """Return prose body excluding the leading Markdown H1 title line."""
    lines = markdown_text.splitlines()
    if lines and lines[0].lstrip().startswith("# "):
        body_lines = lines[1:]
        while body_lines and not body_lines[0].strip():
            body_lines = body_lines[1:]
        return "\n".join(body_lines)
    return markdown_text


def find_line_numbers(markdown_text: str, needle: str) -> list[int]:
    """Return 1-indexed line numbers containing needle."""
    hits: list[int] = []
    for idx, line in enumerate(markdown_text.splitlines(), start=1):
        if needle in line:
            hits.append(idx)
    return hits


def scan_chapter_text(markdown_text: str) -> dict[str, Any]:
    """Run deterministic automated hygiene checks on a single chapter Markdown file."""
    body = extract_body(markdown_text)
    cjk_chars = len(CJK_PATTERN.findall(body))

    anachronisms: list[dict[str, Any]] = []
    for term in MODERN_ANACHRONISMS:
        count = body.count(term)
        if count:
            anachronisms.append(
                {
                    "term": term,
                    "count": count,
                    "lines": find_line_numbers(markdown_text, term),
                }
            )

    english_tokens: list[dict[str, Any]] = []
    seen_eng: dict[str, list[int]] = {}
    for idx, line in enumerate(markdown_text.splitlines(), start=1):
        if idx == 1 and line.lstrip().startswith("# "):
            continue
        for match in ENGLISH_TOKEN_PATTERN.finditer(line):
            tok = match.group(0)
            seen_eng.setdefault(tok, []).append(idx)
    for tok, lines in sorted(seen_eng.items()):
        english_tokens.append({"token": tok, "count": len(lines), "lines": lines})

    traditional: dict[str, int] = {}
    for ch in TRADITIONAL_CHECK_SET:
        cnt = body.count(ch)
        if cnt:
            traditional[ch] = cnt

    cliches: dict[str, int] = {}
    for phrase in AI_CLICHES:
        cnt = body.count(phrase)
        if cnt:
            cliches[phrase] = cnt

    format_leaks: list[str] = [tok for tok in FORMAT_LEAK_PATTERNS if tok in body]

    return {
        "cjk_chars": cjk_chars,
        "modern_anachronisms": anachronisms,
        "modern_anachronism_count": sum(item["count"] for item in anachronisms),
        "english_tokens": english_tokens,
        "english_token_count": sum(item["count"] for item in english_tokens),
        "traditional_chars": traditional,
        "traditional_char_count": sum(traditional.values()),
        "ai_cliches": cliches,
        "ai_cliche_count": sum(cliches.values()),
        "format_leaks": format_leaks,
        "format_leak_count": len(format_leaks),
    }
