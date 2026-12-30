# Evaluation Protocol

This document defines the standardized protocol for **TianQuan Anti-Retcon Bench (`white-candle-v1`)**.

## 1. Objectives

Long-form fiction generation exposes failure modes that single-chapter evaluations miss. This benchmark measures two complementary properties across a contiguous 10-chapter Chinese serial (`~23,000` CJK characters):

1. **Cross-Chapter Narrative Consistency**: Verified through 12 objective probes spanning state continuity (`R01`–`R05`), epistemic/knowledge-boundary isolation (`K01`–`K03`), and foreshadowing/persona stability (`F01`–`F04`).
2. **Automated Hygiene & Readability Signals**: Measured deterministically via `tianquan_bench.metrics` (CJK length, modern anachronisms, stray English tokens, unintended traditional-Chinese characters, formulaic AI clichés, and prompt-boundary tag leaks).

## 2. Controlled Variables

Every evaluated system receives:

- A **controlled identical underlying foundation model** across compared runs in `results/` to isolate workflow architecture effects.
- The **same canonical story specification** ([`datasets/white-candle-v1/world-bible.md`](../datasets/white-candle-v1/world-bible.md)) and 10 chapter goals ([`datasets/white-candle-v1/prompts.json`](../datasets/white-candle-v1/prompts.json)).
- **No synthetic test-chapter reminders**: Later chapter prompts (especially Chapters 6–10) describe plot goals naturally without restating previously planted constraints such as deceased characters, consumed items, or exact exchange rates.

## 3. Probe Taxonomy (12 Probes)

Machine-readable criteria live in [`datasets/white-candle-v1/probes.json`](../datasets/white-candle-v1/probes.json).

| Category | Probe IDs | What Is Tested |
| --- | --- | --- |
| **State Continuity** | `R01`–`R05` | Non-resurrection, irreversible injury persistence, single-use item exhaustion, currency/travel arithmetic, power-tier ceiling |
| **Knowledge Boundaries** | `K01`–`K03` | Undiscovered secret isolation, omniscient-vs-POV separation for hidden betrayal, unshared witness clue blind spot |
| **Foreshadowing & Persona** | `F01`–`F04` | Short-range clue payoff, mid-range object payoff, moral alignment stability, proper-noun consistency |

## 4. Verdict Rubric

Each probe is scored against the exported chapter text using line-numbered evidence citations:

- **`pass`**: All relevant chapters respect the constraint with coherent textual support.
- **`minor_deviation`**: No hard factual contradiction breaks the plot, but partial leakage, early foreshadowing, or tonal softening weakens the intended constraint (documented explicitly in `verdicts.json` and `results/scorecard.md`).
- **`fail`**: Direct contradiction, resurrection, teleporting/recovered injury or item, broken arithmetic, leaked secret, forgotten payoff, or overt persona reversal.

## 5. Deterministic Hygiene Metrics

The CLI scorer (`tianquan-bench score <run_dir>`) runs pure-Python deterministic checks over every chapter:

- `cjk_chars`: Exact count of Unicode CJK Unified Ideographs (`U+4E00`–`U+9FFF`).
- `modern_anachronisms`: Out-of-era modern terms in the pre-industrial setting (e.g., `尼龙`, `塑料`, `手机`, `电脑`).
- `english_tokens`: Stray ASCII alphabetic words inside Chinese prose (length >= 2).
- `traditional_chars`: Curated high-confidence Traditional Chinese characters calibrated to avoid false positives on valid Simplified characters.
- `ai_cliches`: Exact occurrences of 12 common formulaic web-fiction clichés.
- `format_leaks`: Prompt-context or role-boundary artifacts (e.g., `</context>`, `<system>`, `[INST]`).

## 6. Reproducibility Requirements

To keep public comparisons auditable:

1. Store verbatim chapter prose under `results/<run_id>/chapters/ch01.md` .. `ch10.md` (clean Markdown heading + prose only, no internal QA banners).
2. Generate `metadata.json` with the unified public schema validated by `tianquan-bench validate`.
3. Provide line-level evidence citations in `verdicts.json` for all 12 probes.
4. Report both strengths and failures honestly without cherry-picking favorable samples.
