"""Command-line interface for TianQuan Anti-Retcon Bench."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .metrics import scan_chapter_text
from .runner import run_baseline
from .schema import discover_run_dirs, validate_repo


def _default_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _cmd_validate(repo_root: Path) -> int:
    errors = validate_repo(repo_root)
    if errors:
        print(f"Validation FAILED ({len(errors)} error(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1
    runs = discover_run_dirs(repo_root)
    print(f"Validation PASSED: dataset=white-candle-v1, runs={len(runs)} ({', '.join(r.name for r in runs)})")
    return 0


def _cmd_score(run_dir: Path, as_json: bool) -> int:
    chapters_dir = run_dir / "chapters"
    if not chapters_dir.is_dir():
        print(f"Error: chapters directory not found at {chapters_dir}", file=sys.stderr)
        return 2
    files = sorted(chapters_dir.glob("ch*.md"))
    if not files:
        print(f"Error: no ch*.md files found in {chapters_dir}", file=sys.stderr)
        return 2
    rows = []
    for f in files:
        res = scan_chapter_text(f.read_text(encoding="utf-8"))
        rows.append({"file": f.name, **res})
    totals = {
        "chapters": len(rows),
        "total_cjk_chars": sum(r["cjk_chars"] for r in rows),
        "anachronisms": sum(r["modern_anachronism_count"] for r in rows),
        "english_tokens": sum(r["english_token_count"] for r in rows),
        "traditional_chars": sum(r["traditional_char_count"] for r in rows),
        "ai_cliches": sum(r["ai_cliche_count"] for r in rows),
        "format_leaks": sum(r["format_leak_count"] for r in rows),
    }
    if as_json:
        print(json.dumps({"run_dir": str(run_dir), "totals": totals, "chapters": rows}, ensure_ascii=False, indent=2))
        return 0
    print(f"=== Automated Hygiene Score: {run_dir.name} ===")
    print(f"{'Chapter':<10} {'CJK':>6} {'Anach':>6} {'Eng':>5} {'Trad':>5} {'Cliche':>6} {'Leak':>5}")
    for r in rows:
        print(
            f"{r['file']:<10} {r['cjk_chars']:>6} {r['modern_anachronism_count']:>6} "
            f"{r['english_token_count']:>5} {r['traditional_char_count']:>5} "
            f"{r['ai_cliche_count']:>6} {r['format_leak_count']:>5}"
        )
    print("-" * 49)
    print(
        f"{'TOTAL':<10} {totals['total_cjk_chars']:>6} {totals['anachronisms']:>6} "
        f"{totals['english_tokens']:>5} {totals['traditional_chars']:>5} "
        f"{totals['ai_cliches']:>6} {totals['format_leaks']:>5}"
    )
    return 0


def _cmd_compare(repo_root: Path) -> int:
    run_dirs = discover_run_dirs(repo_root)
    if not run_dirs:
        print("No recorded runs found under results/.", file=sys.stderr)
        return 1
    header = f"| {'Run ID':<34} | {'Chapters':>8} | {'CJK':>7} | {'Probes (P/M/F)':>14} | {'Anach':>5} | {'Eng':>3} | {'Trad':>4} | {'Leak':>4} | {'Cliche':>6} | {'Mean s':>6} |"
    sep = f"| {'-'*34} | {'-'*8} | {'-'*7} | {'-'*14} | {'-'*5} | {'-'*3} | {'-'*4} | {'-'*4} | {'-'*6} | {'-'*6} |"
    print(header)
    print(sep)
    for rd in run_dirs:
        meta = json.loads((rd / "metadata.json").read_text(encoding="utf-8"))
        verdicts = json.loads((rd / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]
        s = meta["summary"]
        p_cnt = sum(1 for v in verdicts if v["status"] == "pass")
        m_cnt = sum(1 for v in verdicts if v["status"] == "minor_deviation")
        f_cnt = sum(1 for v in verdicts if v["status"] == "fail")
        print(
            f"| {rd.name:<34} | {s['chapters_completed']:>8} | {s['total_cjk_chars']:>7} | "
            f"{f'{p_cnt}/{m_cnt}/{f_cnt}':>14} | {s['anachronism_count']:>5} | "
            f"{s['english_token_count']:>3} | {s['traditional_char_count']:>4} | "
            f"{s['format_leak_count']:>4} | {s['ai_cliche_count']:>6} | {s['mean_first_draft_latency_sec']:>6.1f} |"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tianquan-bench",
        description="TianQuan Anti-Retcon Bench validation, scoring, comparison, and runner CLI.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=_default_repo_root(),
        help="Repository root directory (defaults to package parent).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="Validate dataset schemas, recorded metadata, and verdicts.")

    p_score = sub.add_parser("score", help="Run deterministic hygiene checks on a run directory.")
    p_score.add_argument("run_dir", type=Path, help="Path to a run directory containing chapters/ch*.md.")
    p_score.add_argument("--json", action="store_true", help="Output JSON instead of text table.")

    sub.add_parser("compare", help="Print side-by-side comparison table across all recorded runs.")

    p_run = sub.add_parser("run", help="Execute the multi-turn chat baseline using environment API credentials.")
    p_run.add_argument("--smoke", action="store_true", help="Run a single connectivity smoke call.")
    p_run.add_argument("--max-chapters", type=int, default=10, help="Maximum chapters to generate (1..10).")
    p_run.add_argument("--output-dir", type=Path, default=Path("results/local-baseline"), help="Output run directory.")

    args = parser.parse_args(argv)
    if args.command == "validate":
        return _cmd_validate(args.repo_root.resolve())
    if args.command == "score":
        target = args.run_dir if args.run_dir.is_absolute() else (Path.cwd() / args.run_dir)
        return _cmd_score(target.resolve(), args.json)
    if args.command == "compare":
        return _cmd_compare(args.repo_root.resolve())
    if args.command == "run":
        out_dir = args.output_dir if args.output_dir.is_absolute() else (Path.cwd() / args.output_dir)
        return run_baseline(args.repo_root.resolve(), out_dir.resolve(), max_chapters=args.max_chapters, smoke=args.smoke)
    return 2
