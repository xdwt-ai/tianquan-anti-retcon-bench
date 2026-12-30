"""Schema validation for datasets, recorded runs, and verdict files."""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any

from .metrics import scan_chapter_text

VALID_SYSTEM_TYPES = {"multi_turn_chat", "structured_workflow", "agentic_pipeline", "other"}
VALID_VERDICT_STATUSES = {"pass", "minor_deviation", "fail"}
REQUIRED_METADATA_KEYS = {
    "schema_version",
    "run_id",
    "dataset_id",
    "system_name",
    "system_type",
    "system_version",
    "evaluation_control",
    "evaluated_at",
    "chapter_length_target",
    "summary",
    "chapters",
}
REQUIRED_SUMMARY_KEYS = {
    "chapters_completed",
    "total_cjk_chars",
    "mean_cjk_chars",
    "median_cjk_chars",
    "mean_first_draft_latency_sec",
    "anachronism_count",
    "english_token_count",
    "traditional_char_count",
    "ai_cliche_count",
    "format_leak_count",
}


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def discover_run_dirs(repo_root: Path) -> list[Path]:
    """Return sorted run directories containing metadata.json under results/."""
    results_dir = repo_root / "results"
    if not results_dir.exists():
        return []
    return sorted(
        p for p in results_dir.iterdir() if p.is_dir() and (p / "metadata.json").is_file()
    )


def validate_dataset(repo_root: Path, dataset_id: str = "white-candle-v1") -> list[str]:
    """Validate dataset specification files and return a list of error strings."""
    errors: list[str] = []
    ds_dir = repo_root / "datasets" / dataset_id
    for filename in ("world-bible.md", "probes.json", "prompts.json"):
        if not (ds_dir / filename).is_file():
            errors.append(f"Missing dataset file: datasets/{dataset_id}/{filename}")
    if errors:
        return errors

    probes_doc = _read_json(ds_dir / "probes.json")
    prompts_doc = _read_json(ds_dir / "prompts.json")

    if probes_doc.get("dataset_id") != dataset_id:
        errors.append("probes.json dataset_id mismatch")
    probes = probes_doc.get("probes", [])
    if len(probes) != 12:
        errors.append(f"Expected 12 probes, found {len(probes)}")
    required_probe_fields = {
        "id", "category", "title_en", "title_zh", "planted_chapter",
        "evaluated_chapters", "rule_summary", "pass_criterion", "fail_criterion",
    }
    seen_ids: set[str] = set()
    for p in probes:
        missing = required_probe_fields - set(p.keys())
        if missing:
            errors.append(f"Probe {p.get('id')} missing fields: {sorted(missing)}")
        pid = p.get("id")
        if pid in seen_ids:
            errors.append(f"Duplicate probe id: {pid}")
        seen_ids.add(pid)

    if prompts_doc.get("dataset_id") != dataset_id:
        errors.append("prompts.json dataset_id mismatch")
    chapters = prompts_doc.get("chapters", [])
    if len(chapters) != 10:
        errors.append(f"Expected 10 chapter prompts, found {len(chapters)}")
    if [c.get("chapter") for c in chapters] != list(range(1, 11)):
        errors.append("prompts.json chapters must be numbered 1..10 consecutively")
    if not str(prompts_doc.get("system_setup", "")).strip():
        errors.append("prompts.json system_setup must be non-empty")

    return errors


def validate_run(run_dir: Path, expected_probe_ids: set[str]) -> list[str]:
    """Validate one recorded benchmark run directory against unified public schema."""
    errors: list[str] = []
    label = run_dir.name
    meta_path = run_dir / "metadata.json"
    verdicts_path = run_dir / "verdicts.json"

    if not meta_path.is_file():
        return [f"{label}: missing metadata.json"]
    if not verdicts_path.is_file():
        return [f"{label}: missing verdicts.json"]

    meta = _read_json(meta_path)
    missing_top = REQUIRED_METADATA_KEYS - set(meta.keys())
    if missing_top:
        errors.append(f"{label}: metadata missing keys: {sorted(missing_top)}")
    if meta.get("system_type") not in VALID_SYSTEM_TYPES:
        errors.append(f"{label}: invalid system_type {meta.get('system_type')!r}")

    summary = meta.get("summary", {})
    missing_sum = REQUIRED_SUMMARY_KEYS - set(summary.keys())
    if missing_sum:
        errors.append(f"{label}: summary missing keys: {sorted(missing_sum)}")

    chapters = meta.get("chapters", [])
    if len(chapters) != 10:
        errors.append(f"{label}: expected 10 chapters, found {len(chapters)}")

    cjk_list: list[int] = []
    latencies: list[float] = []
    totals = {
        "anachronism_count": 0,
        "english_token_count": 0,
        "traditional_char_count": 0,
        "ai_cliche_count": 0,
        "format_leak_count": 0,
    }

    for entry in chapters:
        ch_num = entry.get("chapter")
        rel_file = entry.get("file", "")
        ch_path = run_dir / rel_file
        if not ch_path.is_file():
            errors.append(f"{label}: missing chapter file {rel_file}")
            continue
        text = ch_path.read_text(encoding="utf-8")
        scan = scan_chapter_text(text)
        if entry.get("cjk_chars") != scan["cjk_chars"]:
            errors.append(
                f"{label} ch{ch_num:02d}: cjk_chars mismatch metadata={entry.get('cjk_chars')} computed={scan['cjk_chars']}"
            )
        rec_scan = entry.get("automated_scan", {})
        for key in (
            "modern_anachronism_count",
            "english_token_count",
            "traditional_char_count",
            "ai_cliche_count",
            "format_leak_count",
        ):
            if rec_scan.get(key) != scan[key]:
                errors.append(
                    f"{label} ch{ch_num:02d}: automated_scan.{key} mismatch metadata={rec_scan.get(key)} computed={scan[key]}"
                )
        cjk_list.append(scan["cjk_chars"])
        lat = entry.get("first_draft_latency_sec")
        if isinstance(lat, (int, float)):
            latencies.append(float(lat))
        totals["anachronism_count"] += scan["modern_anachronism_count"]
        totals["english_token_count"] += scan["english_token_count"]
        totals["traditional_char_count"] += scan["traditional_char_count"]
        totals["ai_cliche_count"] += scan["ai_cliche_count"]
        totals["format_leak_count"] += scan["format_leak_count"]

    if cjk_list:
        if summary.get("chapters_completed") != len(cjk_list):
            errors.append(f"{label}: summary.chapters_completed mismatch")
        if summary.get("total_cjk_chars") != sum(cjk_list):
            errors.append(f"{label}: summary.total_cjk_chars mismatch")
        expected_mean = round(sum(cjk_list) / len(cjk_list))
        if summary.get("mean_cjk_chars") != expected_mean:
            errors.append(
                f"{label}: summary.mean_cjk_chars={summary.get('mean_cjk_chars')} != {expected_mean}"
            )
        expected_med = round(statistics.median(cjk_list))
        if summary.get("median_cjk_chars") != expected_med:
            errors.append(
                f"{label}: summary.median_cjk_chars={summary.get('median_cjk_chars')} != {expected_med}"
            )
    if latencies:
        expected_lat = round(sum(latencies) / len(latencies), 1)
        if summary.get("mean_first_draft_latency_sec") != expected_lat:
            errors.append(
                f"{label}: summary.mean_first_draft_latency_sec={summary.get('mean_first_draft_latency_sec')} != {expected_lat}"
            )
    for k, v in totals.items():
        if summary.get(k) != v:
            errors.append(f"{label}: summary.{k}={summary.get(k)} != {v}")

    # Validate verdicts.json
    verdicts_doc = _read_json(verdicts_path)
    verdicts = verdicts_doc.get("verdicts", [])
    seen_verdicts: set[str] = set()
    for v in verdicts:
        pid = v.get("probe_id")
        seen_verdicts.add(pid)
        if v.get("status") not in VALID_VERDICT_STATUSES:
            errors.append(f"{label}: invalid verdict status for {pid}: {v.get('status')!r}")
        if not str(v.get("summary", "")).strip():
            errors.append(f"{label}: empty verdict summary for {pid}")
        refs = v.get("evidence_refs", [])
        if not refs:
            errors.append(f"{label}: missing evidence_refs for {pid}")
        for ref in refs:
            ch = ref.get("chapter")
            if not isinstance(ch, int) or not (1 <= ch <= 10):
                errors.append(f"{label}: invalid evidence chapter for {pid}: {ch!r}")
                continue
            ch_file = run_dir / "chapters" / f"ch{ch:02d}.md"
            if not ch_file.is_file():
                errors.append(f"{label}: evidence points to missing file {ch_file.name}")
    missing_probes = expected_probe_ids - seen_verdicts
    if missing_probes:
        errors.append(f"{label}: verdicts.json missing probes: {sorted(missing_probes)}")

    return errors


def validate_repo(repo_root: Path) -> list[str]:
    """Validate dataset, all recorded results, and results/summary.json."""
    errors = validate_dataset(repo_root)
    if errors:
        return errors
    probes_doc = _read_json(repo_root / "datasets" / "white-candle-v1" / "probes.json")
    expected_ids = {p["id"] for p in probes_doc["probes"]}
    run_dirs = discover_run_dirs(repo_root)
    if not run_dirs:
        errors.append("No run directories found under results/")
        return errors
    for rd in run_dirs:
        errors.extend(validate_run(rd, expected_ids))

    summary_path = repo_root / "results" / "summary.json"
    if not summary_path.is_file():
        errors.append("Missing results/summary.json")
    else:
        summary_doc = _read_json(summary_path)
        run_ids_in_summary = {r.get("run_id") for r in summary_doc.get("runs", [])}
        actual_ids = {rd.name for rd in run_dirs}
        if not actual_ids.issubset(run_ids_in_summary):
            errors.append(f"results/summary.json missing runs: {sorted(actual_ids - run_ids_in_summary)}")
    return errors
