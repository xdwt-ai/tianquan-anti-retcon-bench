# Methodology & Limitations

## 1. Compared Architectures

The reference evaluation compares two workflows under a controlled identical underlying foundation model:

1. **Direct Multi-Turn Chat Baseline (`direct-chat-baseline`)**: Represents standard usage in a single conversational context. The world bible is provided once in the system setup, followed by natural chapter-by-chapter prompts using `src/tianquan_bench/runner.py`.
2. **TianQuan AI Agent (`tianquan-ai-agent`, v0.3.2)**: Externalizes character states, irreversible injuries, consumable inventory, epistemic boundaries, world rules, and open foreshadowing items into structured persistent state updated after each adopted chapter, paired with pre-adoption consistency and editorial checks.

*(An earlier `0.2.5` baseline was also evaluated internally during development; it revealed latency bottlenecks, missing long-form checks, and strict hardcoded word-count floors that were subsequently addressed before the `0.3.2` evaluation. Full verbatim exports in `results/` reflect the clean 10/10-chapter runs for the direct chat baseline and TianQuan AI Agent.)*

## 2. Public Disclosure of Known Limitations

A credible benchmark documents where the evaluated systems—including the authors' own platform—still fall short. In the recorded `tianquan-ai-agent` run (configured with a `2,400–3,000` CJK character target), four limitations remain:

1. **Short First Drafts on Long-Chapter Targets**: First drafts averaged `1,669` CJK characters (`1,296–2,303`), requiring 1–3 upward expansion rounds on most chapters to approach or exceed `2,400` characters. Chapter 9 ended at `1,712` CJK characters despite revision attempts, and only 5 of 10 final chapters reached `>= 2,400` CJK characters.
2. **Conservative Guardrail False Positive on Flashbacks**: During Chapter 5, flashback mentions of deceased character Zhao San triggered a false-positive high-risk state warning even though the chapter respected the non-resurrection rule, requiring manual author confirmation to proceed.
3. **Single-Scene Persona Variance**: In Chapter 7, the protagonist assisted an endangered mother and child briefly (*"I'll help, but only for three breaths"*) and escorted them to a tea shed. While restrained, this reads slightly softer than the strict self-interest baseline and illustrates sampling variance in literary tone.
4. **Minor Continuity Artifacts Requiring Author Review**: Small local blemishes still escaped automated checks—for example, a newly picked-up intact paper effigy described as partially scorched in Chapter 2, an early hint regarding Zhou Qing's allegiance prior to Chapter 7 (`K02`), and a brief reference to having seen half a line of `借影术` in an old copy in Chapter 8.

## 3. Scope Constraints & Non-Claims

- **Sample Size**: This dataset covers a single genre (weird-cultivation suspense) across 10 chapters (`~23,000` CJK characters) and 1 base model. Results should **not** be extrapolated as universal claims across 100+ chapter novels, romance/historical genres, or other frontier models without running additional datasets.
- **Literary Quality**: Automated hygiene checks and consistency probes verify constraint fidelity, not commercial market performance, pacing appeal, or reader retention.
- **No Unattended Autonomy Claim**: The evidence supports using structured state management as an author-supervised drafting aid, not as a fully autonomous "one-click novel generator."
- **Token & Latency Accounting**: Reported latency measures first-draft generation time per chapter. Multi-round revisions add wall-clock time on chapters requiring expansion or editorial clarification.
