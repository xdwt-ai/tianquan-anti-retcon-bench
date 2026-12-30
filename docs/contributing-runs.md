# Contributing Benchmark Runs

Thank you for helping expand **TianQuan Anti-Retcon Bench**. Community contributions follow the shared governance rules in [`xdwt-ai/.github/CONTRIBUTING.md`](https://github.com/xdwt-ai/.github/blob/main/CONTRIBUTING.md) (issue-first workflow, descriptive branch names, squash-merged pull requests, and DCO `Signed-off-by` commits via `git commit -s`).

## Submitting a New System or Model Run

1. Open an issue describing the model, workflow/system version, API settings, and any configuration flags used.
2. Create a new directory under `results/<run-id>/`:
   ```text
   results/<run-id>/
   ├── metadata.json       # Unified public run schema
   ├── verdicts.json       # 12 probe verdicts with chapter/line evidence
   └── chapters/
       ├── ch01.md
       ├── ...
       └── ch10.md
   ```
3. Ensure every chapter file contains only the clean heading (`# 第N章：<title>`) and the generated prose verbatim (no system logs, API keys, or internal banners).
4. Run the validator and test suite before opening a pull request:
   ```bash
   PYTHONPATH=src python -m tianquan_bench score results/<run-id>
   PYTHONPATH=src python -m tianquan_bench validate
   PYTHONPATH=src python -m unittest discover -s tests -v
   ```
5. Update `results/summary.json` and `results/scorecard.md` only if you are adding an agreed public baseline; otherwise keep changes scoped to `results/<run-id>/` so reviewers can verify cleanly.

## Disclosure Rules

- Never commit API keys, endpoint tokens, private account identifiers, or personal paths.
- Report exact base model identifiers and sampling parameters when known.
- Document known failures, truncations, or manual interventions transparently in `verdicts.json` or a run note.
