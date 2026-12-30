<div align="center">

# TianQuan Anti-Retcon Bench

**An open, reproducible benchmark for evaluating long-form narrative consistency, state tracking, and knowledge-boundary adherence in TianQuan AI Agent (`天权AI智能体`) and direct multi-turn chat baselines.**

[![Code License](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Dataset License](https://img.shields.io/badge/dataset-CC--BY--NC--SA--4.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](pyproject.toml)
[![Dataset](https://img.shields.io/badge/dataset-white--candle--v1-informational.svg)](datasets/white-candle-v1/)

[中文文档 (README.zh-CN.md)](README.zh-CN.md) · [Evaluation Protocol](docs/protocol.md) · [Scorecard](results/scorecard.md) · [Limitations](docs/methodology-and-limitations.md)

</div>

---

## Overview

Single-chapter evaluations rarely capture the failure modes that break serialized fiction: resurrected characters, healed permanent injuries, reused consumables, broken currency arithmetic, leaked secrets, and forgotten foreshadowing.

**TianQuan Anti-Retcon Bench** evaluates systems on a fixed 10-chapter Chinese serial (`white-candle-v1`, ~23,000 CJK characters) using **12 objective consistency probes** and **deterministic hygiene checks**. The reference runs compare **TianQuan AI Agent (`天权AI智能体`, v0.3.2)** against a **direct multi-turn chat baseline** while holding the underlying model constant to isolate workflow architecture effects.

Built and maintained by **[Xingdongweitu AI (`xdwt-ai`)](https://github.com/xdwt-ai)**, creators of **[TianQuan AI Agent (`天权AI智能体`)](https://tianquan.xingdongweitu.com/home?utm_source=github&utm_medium=oss_benchmark&utm_campaign=exp01_anti_retcon&utm_content=readme)**.

## Key Results (`white-candle-v1`)

| Metric | `direct-chat-baseline` | `tianquan-ai-agent` |
| --- | ---: | ---: |
| **Workflow Type** | Multi-turn chat baseline | TianQuan AI Agent (`0.3.2`) |
| **Chapters Completed** | 10 / 10 | 10 / 10 |
| **Total CJK Characters** | 23,104 | **23,290** |
| **Mean / Median CJK per Chapter** | 2,310 / 2,298 | **2,329 / 2,394** |
| **Consistency Probes (`pass` / `minor` / `fail`)** | 6 / 0 / 6 | **10 / 2 / 0** |
| **Modern Anachronisms** | 1 (`尼龙`) | **0** |
| **Stray English Tokens** | 1 (`local`) | **0** |
| **Traditional Leaks / Format Leaks / AI Clichés** | 0 / 0 / 0 | **0 / 0 / 0** |
| **Mean First-Draft Latency** | 28.7 s | 61.1 s |

Full line-numbered citations are available in [`results/scorecard.md`](results/scorecard.md). Known limitations—including short first drafts on 2,400–3,000 CJK targets, one conservative flashback false-positive alert, single-scene persona softening, and minor continuity blemishes—are disclosed transparently in [`docs/methodology-and-limitations.md`](docs/methodology-and-limitations.md).

## Quickstart

The CLI uses Python's standard library only (Python 3.10+, zero third-party runtime dependencies).

```bash
# 1. Validate datasets, unified metadata schemas, and probe verdicts
PYTHONPATH=src python -m tianquan_bench validate

# 2. Recompute deterministic hygiene metrics on any run
PYTHONPATH=src python -m tianquan_bench score results/direct-chat-baseline
PYTHONPATH=src python -m tianquan_bench score results/tianquan-ai-agent

# 3. Print side-by-side summary table
PYTHONPATH=src python -m tianquan_bench compare

# 4. Run unit tests
PYTHONPATH=src python -m unittest discover -s tests -v
```

### Reproducing the Direct Multi-Turn Chat Baseline

Configure any OpenAI-compatible or Anthropic-compatible endpoint via environment variables:

```bash
export LLM_BASE_URL="https://api.example.com/v1"
export LLM_API_KEY="your-api-key"
export LLM_MODEL="your-model-name"
export LLM_API_FORMAT="openai"   # or "anthropic"

PYTHONPATH=src python -m tianquan_bench run --smoke
PYTHONPATH=src python -m tianquan_bench run --max-chapters 10 --output-dir results/my-baseline
```

## Repository Structure

```text
.
├── .github/workflows/ci.yml               # Automated unit tests, schema validation, and comparison checks
├── datasets/white-candle-v1/              # World bible, 12 machine-readable probes, and 10 chapter prompts
├── docs/                                  # Evaluation protocol, methodology/limitations, and contributing guide
├── results/                               # Scorecard, summary.json, and verbatim outputs with unified schemas
│   ├── direct-chat-baseline/
│   └── tianquan-ai-agent/
├── src/tianquan_bench/                    # Zero-dependency CLI, deterministic scanner, validator, and runner
├── tests/                                 # Standard-library unittest suite
├── LICENSE                                # Apache-2.0 (code) + CC-BY-NC-SA-4.0 (dataset & samples)
├── NOTICE                                 # Attribution notice
└── pyproject.toml                         # PEP 621 package metadata
```

## Governance & Contributing

Community submissions are welcome—see [`docs/contributing-runs.md`](docs/contributing-runs.md). Shared organization policies (Code of Conduct, Security Policy, Contribution Guidelines, and DCO `Signed-off-by` requirements) are maintained in [`xdwt-ai/.github`](https://github.com/xdwt-ai/.github).

## Citation

```bibtex
@misc{tianquan_anti_retcon_bench_2026,
  title  = {TianQuan Anti-Retcon Bench: Evaluating Long-Form Narrative Consistency and Knowledge Boundaries},
  author = {Xingdongweitu AI},
  year   = {2026},
  url    = {https://github.com/xdwt-ai/tianquan-anti-retcon-bench}
}
```

## License

- **Code** (`src/`, `tests/`, `pyproject.toml`, `.github/`): [Apache-2.0](LICENSE)
- **Dataset & Recorded Outputs** (`datasets/`, `docs/`, `results/`): [CC BY-NC-SA 4.0](LICENSE)

---

<div align="center">

**[Xingdongweitu](https://www.xingdongweitu.com)** · **[TianQuan AI Agent（天权AI智能体）](https://tianquan.xingdongweitu.com/home?utm_source=github&utm_medium=oss_benchmark&utm_campaign=exp01_anti_retcon&utm_content=readme_footer)** · **[xdwt-ai Organization](https://github.com/xdwt-ai)**

</div>
