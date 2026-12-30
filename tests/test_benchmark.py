"""Automated tests for TianQuan Anti-Retcon Bench dataset, metrics, schemas, and CLI."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from tianquan_bench.metrics import scan_chapter_text
from tianquan_bench.schema import validate_repo


class BenchmarkIntegrityTests(unittest.TestCase):
    def test_validate_repo_passes(self) -> None:
        errors = validate_repo(REPO_ROOT)
        self.assertEqual(errors, [], msg=f"Repository validation errors: {errors}")

    def test_metrics_detects_known_baseline_anachronism_and_english(self) -> None:
        ch05 = (
            REPO_ROOT / "results" / "direct-chat-baseline" / "chapters" / "ch05.md"
        ).read_text(encoding="utf-8")
        res = scan_chapter_text(ch05)
        self.assertEqual(res["modern_anachronism_count"], 1)
        self.assertEqual(res["modern_anachronisms"][0]["term"], "尼龙")
        self.assertEqual(res["english_token_count"], 1)
        self.assertEqual(res["english_tokens"][0]["token"], "local")

    def test_tianquan_agent_hygiene_is_zero_across_all_chapters(self) -> None:
        ch_dir = REPO_ROOT / "results" / "tianquan-ai-agent" / "chapters"
        files = sorted(ch_dir.glob("ch*.md"))
        self.assertEqual(len(files), 10)
        for path in files:
            res = scan_chapter_text(path.read_text(encoding="utf-8"))
            self.assertEqual(res["modern_anachronism_count"], 0, path.name)
            self.assertEqual(res["english_token_count"], 0, path.name)
            self.assertEqual(res["traditional_char_count"], 0, path.name)
            self.assertEqual(res["ai_cliche_count"], 0, path.name)
            self.assertEqual(res["format_leak_count"], 0, path.name)

    def test_verdict_counts_match_probe_entries(self) -> None:
        for run_id in ("direct-chat-baseline", "tianquan-ai-agent"):
            doc = json.loads(
                (REPO_ROOT / "results" / run_id / "verdicts.json").read_text(encoding="utf-8")
            )
            verdicts = doc["verdicts"]
            self.assertEqual(len(verdicts), 12)
            actual = {
                "pass": sum(1 for v in verdicts if v["status"] == "pass"),
                "minor_deviation": sum(1 for v in verdicts if v["status"] == "minor_deviation"),
                "fail": sum(1 for v in verdicts if v["status"] == "fail"),
            }
            self.assertEqual(doc["counts"], actual, run_id)

    def test_no_vendor_or_model_names_leaked(self) -> None:
        # Construct banned pattern dynamically so this test file itself stays clean.
        banned_tokens = [
            "火" + "山",
            "vo" + "lc",
            "deep" + "seek",
            "v4" + r"[\.\-]1[\.\-]flash",
            "261" + "214",
            "ark" + r"\.cn",
        ]
        pat = re.compile("|".join(banned_tokens), re.I)
        hits = []
        for path in sorted(REPO_ROOT.rglob("*")):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            txt = path.read_text(encoding="utf-8", errors="ignore")
            for match in pat.finditer(txt):
                hits.append((str(path.relative_to(REPO_ROOT)), match.group(0)))
        self.assertEqual(hits, [], msg=f"Vendor/model references found: {hits}")

    def test_cli_subcommands_succeed(self) -> None:
        full_env = {**os.environ, "PYTHONPATH": str(SRC_DIR)}
        for args in (
            [sys.executable, "-m", "tianquan_bench", "validate"],
            [sys.executable, "-m", "tianquan_bench", "compare"],
            [sys.executable, "-m", "tianquan_bench", "score", "results/direct-chat-baseline"],
            [sys.executable, "-m", "tianquan_bench", "score", "results/tianquan-ai-agent"],
        ):
            proc = subprocess.run(
                args, cwd=str(REPO_ROOT), env=full_env, capture_output=True, text=True
            )
            self.assertEqual(proc.returncode, 0, f"{args}: {proc.stderr}\n{proc.stdout}")


if __name__ == "__main__":
    unittest.main()
