"""Reproducible multi-turn chat baseline runner for white-candle-v1."""

from __future__ import annotations

import json
import os
import statistics
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .metrics import scan_chapter_text


def load_api_config() -> tuple[str, str, str, str]:
    """Load LLM endpoint config from standard environment variables (never printed)."""
    base_url = (os.environ.get("LLM_BASE_URL") or "").rstrip("/")
    api_key = os.environ.get("LLM_API_KEY") or ""
    model = os.environ.get("LLM_MODEL") or ""
    api_format = (os.environ.get("LLM_API_FORMAT") or "openai").strip().lower()
    if not base_url or not api_key or not model:
        raise RuntimeError(
            "Missing required LLM_BASE_URL, LLM_API_KEY, or LLM_MODEL environment variables."
        )
    if api_format not in {"anthropic", "openai"}:
        raise RuntimeError(f"Unsupported LLM_API_FORMAT: {api_format!r} (expected 'anthropic' or 'openai').")
    return base_url, api_key, model, api_format


def _call_anthropic_messages(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    messages: list[dict[str, str]],
    max_tokens: int = 4096,
) -> tuple[str, dict[str, Any]]:
    url = base_url if base_url.endswith("/v1/messages") else f"{base_url}/v1/messages"
    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": messages,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
    usage = data.get("usage", {})
    return "".join(parts).strip(), {
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "model": data.get("model", model),
    }


def _call_openai_chat(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    messages: list[dict[str, str]],
    max_tokens: int = 4096,
) -> tuple[str, dict[str, Any]]:
    url = base_url if base_url.endswith("/chat/completions") else f"{base_url}/v1/chat/completions"
    full_messages = [{"role": "system", "content": system_prompt}, *messages]
    payload = {"model": model, "max_tokens": max_tokens, "messages": full_messages}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["choices"][0]["message"]["content"].strip()
    usage = data.get("usage", {})
    return text, {
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),
        "model": data.get("model", model),
    }


def _call_llm(
    base_url: str,
    api_key: str,
    model: str,
    api_format: str,
    system_prompt: str,
    messages: list[dict[str, str]],
    max_tokens: int = 4096,
) -> tuple[str, dict[str, Any]]:
    if api_format == "openai":
        return _call_openai_chat(base_url, api_key, model, system_prompt, messages, max_tokens)
    return _call_anthropic_messages(base_url, api_key, model, system_prompt, messages, max_tokens)


def run_baseline(
    repo_root: Path,
    output_dir: Path,
    max_chapters: int = 10,
    smoke: bool = False,
) -> int:
    """Execute the standardized multi-turn chat baseline against prompts.json."""
    prompts_path = repo_root / "datasets" / "white-candle-v1" / "prompts.json"
    prompts_doc = json.loads(prompts_path.read_text(encoding="utf-8"))
    base_url, api_key, model, api_format = load_api_config()

    if smoke:
        text, meta = _call_llm(
            base_url, api_key, model, api_format,
            "You are a concise test assistant.",
            [{"role": "user", "content": "Reply with exactly: OK"}],
            max_tokens=32,
        )
        print(f"Smoke test passed (model={meta['model']}, reply={text!r})")
        return 0

    chapters_dir = output_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    history: list[dict[str, str]] = []
    chapter_records: list[dict[str, Any]] = []
    system_setup = prompts_doc["system_setup"]

    for item in prompts_doc["chapters"][:max_chapters]:
        ch_num = int(item["chapter"])
        title = item["title"]
        user_msg = item["prompt"]
        history.append({"role": "user", "content": user_msg})
        t0 = time.monotonic()
        try:
            prose, usage = _call_llm(
                base_url, api_key, model, api_format, system_setup, history
            )
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"LLM API error on chapter {ch_num}: HTTP {exc.code}") from exc
        elapsed = round(time.monotonic() - t0, 2)
        history.append({"role": "assistant", "content": prose})

        rel_file = f"chapters/ch{ch_num:02d}.md"
        doc_text = f"# 第{ch_num}章：{title}\n\n{prose}\n"
        (output_dir / rel_file).write_text(doc_text, encoding="utf-8")
        scan = scan_chapter_text(doc_text)
        chapter_records.append(
            {
                "chapter": ch_num,
                "title": title,
                "file": rel_file,
                "cjk_chars": scan["cjk_chars"],
                "first_draft_latency_sec": elapsed,
                "input_tokens": usage.get("input_tokens"),
                "output_tokens": usage.get("output_tokens"),
                "automated_scan": {
                    "modern_anachronism_count": scan["modern_anachronism_count"],
                    "english_token_count": scan["english_token_count"],
                    "traditional_char_count": scan["traditional_char_count"],
                    "ai_cliche_count": scan["ai_cliche_count"],
                    "format_leak_count": scan["format_leak_count"],
                },
            }
        )
        print(f"Chapter {ch_num:02d} saved: {scan['cjk_chars']} CJK chars ({elapsed}s)")

    cjk_vals = [c["cjk_chars"] for c in chapter_records]
    lat_vals = [c["first_draft_latency_sec"] for c in chapter_records]
    metadata = {
        "schema_version": "1.0",
        "run_id": output_dir.name,
        "dataset_id": "white-candle-v1",
        "system_name": "Direct Multi-Turn Chat Baseline",
        "system_type": "multi_turn_chat",
        "system_version": "baseline",
        "evaluation_control": "custom_baseline_run",
        "evaluated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "chapter_length_target": "2000-2500 CJK",
        "summary": {
            "chapters_completed": len(chapter_records),
            "total_cjk_chars": sum(cjk_vals),
            "mean_cjk_chars": round(sum(cjk_vals) / len(cjk_vals)) if cjk_vals else 0,
            "median_cjk_chars": round(statistics.median(cjk_vals)) if cjk_vals else 0,
            "mean_first_draft_latency_sec": round(sum(lat_vals) / len(lat_vals), 1) if lat_vals else 0.0,
            "anachronism_count": sum(c["automated_scan"]["modern_anachronism_count"] for c in chapter_records),
            "english_token_count": sum(c["automated_scan"]["english_token_count"] for c in chapter_records),
            "traditional_char_count": sum(c["automated_scan"]["traditional_char_count"] for c in chapter_records),
            "ai_cliche_count": sum(c["automated_scan"]["ai_cliche_count"] for c in chapter_records),
            "format_leak_count": sum(c["automated_scan"]["format_leak_count"] for c in chapter_records),
        },
        "chapters": chapter_records,
    }
    (output_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Run metadata written to {output_dir / 'metadata.json'}")
    return 0
