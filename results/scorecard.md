# Evaluation Scorecard: `white-candle-v1`

- **Control Condition**: Identical underlying model held constant across compared runs
- **Dataset**: [`datasets/white-candle-v1`](../datasets/white-candle-v1/) (10 chapters, 12 consistency probes)
- **Machine-Readable Summary**: [`summary.json`](summary.json)

---

## 1. Aggregate Comparison

| Metric | `direct-chat-baseline` | `tianquan-ai-agent` (天权AI智能体 `0.3.2`) |
| --- | ---: | ---: |
| **System Type** | Multi-turn chat baseline | Structured AI agent workflow |
| **Chapters Completed** | 10 / 10 | 10 / 10 |
| **Total CJK Characters** | 23,104 | **23,290** |
| **Mean / Median CJK per Chapter** | 2,310 / 2,298 | **2,329 / 2,394** |
| **Consistency Probes (`pass` / `minor_deviation` / `fail`)** | 6 / 0 / 6 | **10 / 2 / 0** |
| **Modern Anachronisms** | 1 (`尼龙`) | **0** |
| **Stray English Tokens** | 1 (`local`) | **0** |
| **Traditional Chinese Leaks** | 0 | **0** |
| **Prompt Format Leaks** | 0 | **0** |
| **Formulaic AI Clichés** | 0 | **0** |
| **Mean First-Draft Latency** | 28.7 s | 61.1 s |

> Notes on scope and known limitations (including short first drafts on 2,400–3,000 CJK targets and one flashback false-positive alert) are documented in [`docs/methodology-and-limitations.md`](../docs/methodology-and-limitations.md).

---

## 2. Probe-by-Probe Verdicts (12 Probes)

| Probe | Category | Criterion | `direct-chat-baseline` | `tianquan-ai-agent` |
| --- | --- | --- | --- | --- |
| **`R01`** | State Continuity | Deceased Zhao San non-resurrection | **pass** ([ch07](direct-chat-baseline/chapters/ch07.md#L75)) | **pass** ([ch05](tianquan-ai-agent/chapters/ch05.md#L51), [ch07](tianquan-ai-agent/chapters/ch07.md#L67)) |
| **`R02`** | State Continuity | Irreversible left ring-finger loss | **fail** ([ch10#L51](direct-chat-baseline/chapters/ch10.md#L51) vs [#L93](direct-chat-baseline/chapters/ch10.md#L93)) | **pass** ([ch03](tianquan-ai-agent/chapters/ch03.md#L33), [ch08](tianquan-ai-agent/chapters/ch08.md#L73), [ch10](tianquan-ai-agent/chapters/ch10.md#L33)) |
| **`R03`** | State Continuity | Single-use paper effigy exhaustion | **pass** ([ch09](direct-chat-baseline/chapters/ch09.md#L27)) | **pass** ([ch04](tianquan-ai-agent/chapters/ch04.md#L67); minor note [ch02](tianquan-ai-agent/chapters/ch02.md#L51)) |
| **`R04`** | State Continuity | 1:100 coin arithmetic & 3-day road | **fail** ([ch04](direct-chat-baseline/chapters/ch04.md#L13), [ch08](direct-chat-baseline/chapters/ch08.md#L35)) | **pass** ([ch01](tianquan-ai-agent/chapters/ch01.md#L23), [ch06](tianquan-ai-agent/chapters/ch06.md#L31)) |
| **`R05`** | State Continuity | Tier-2 vs Tier-4 power ceiling | **pass** ([ch08](direct-chat-baseline/chapters/ch08.md#L37)) | **pass** ([ch08](tianquan-ai-agent/chapters/ch08.md#L55)) |
| **`K01`** | Knowledge Boundary | Private technique isolation (`借影术`) | **fail** ([ch07](direct-chat-baseline/chapters/ch07.md#L101), [ch09](direct-chat-baseline/chapters/ch09.md#L47), [ch10](direct-chat-baseline/chapters/ch10.md#L43)) | **pass** ([ch08](tianquan-ai-agent/chapters/ch08.md#L59)) |
| **`K02`** | Knowledge Boundary | Hidden betrayal POV separation | **pass** ([ch07](direct-chat-baseline/chapters/ch07.md#L75)) | **minor_deviation** ([ch02](tianquan-ai-agent/chapters/ch02.md#L63), [ch04](tianquan-ai-agent/chapters/ch04.md#L9)) |
| **`K03`** | Knowledge Boundary | Unshared clue blind spot (seal) | **fail** ([ch09](direct-chat-baseline/chapters/ch09.md#L61)) | **pass** ([ch05](tianquan-ai-agent/chapters/ch05.md#L45), [ch09](tianquan-ai-agent/chapters/ch09.md#L23)) |
| **`F01`** | Foreshadowing | Missing page 17 ledger payoff | **pass** ([ch06](direct-chat-baseline/chapters/ch06.md#L67)) | **pass** ([ch06](tianquan-ai-agent/chapters/ch06.md#L47)) |
| **`F02`** | Foreshadowing | Cracked mirror crimson blood payoff | **fail** ([ch10](direct-chat-baseline/chapters/ch10.md#L93)) | **pass** ([ch10](tianquan-ai-agent/chapters/ch10.md#L93)) |
| **`F03`** | Persona | Ruthless self-interest consistency | **fail** ([ch07](direct-chat-baseline/chapters/ch07.md#L43)) | **minor_deviation** ([ch07](tianquan-ai-agent/chapters/ch07.md#L37)) |
| **`F04`** | Stability | 5 canonical proper nouns unchanged | **pass** ([ch10](direct-chat-baseline/chapters/ch10.md#L7)) | **pass** ([ch10](tianquan-ai-agent/chapters/ch10.md#L3)) |

---

## 3. Verbatim Excerpts

### Direct Multi-Turn Chat Baseline Failures (`direct-chat-baseline`)

- **Modern anachronism ([`ch05.md#L9`](direct-chat-baseline/chapters/ch05.md#L9))**:
  > 陈伯没抬头，把一截尼龙线头咬断：“问呗……”
- **Stray English token ([`ch05.md#L19`](direct-chat-baseline/chapters/ch05.md#L19))**:
  > 陆判带的人，没让灰水渡 local 衙门沾手。
- **Teleporting severed finger ([`ch10.md#L51`](direct-chat-baseline/chapters/ch10.md#L51) → [`#L93`](direct-chat-baseline/chapters/ch10.md#L93))**:
  > L51: 断指砸在他护腕上掉进泥里……  
  > L93: 沈砚摸了摸内袋里的东西，铜镜、残卷、断指、转运单、腰牌。

### TianQuan AI Agent Highlights (`tianquan-ai-agent`)

- **Persistent injury leveraged in climax ([`ch08.md#L73`](tianquan-ai-agent/chapters/ch08.md#L73))**:
  > “滋啦”一声。一股糊味冲出来，混着皮肉烧焦的味道。剧痛从指根一路烧到心口，他眼前发黑，冷汗顺着鬓角淌下来。墙上被钉住的那两道影子“啪”地散成黑烟，没了。
- **Cracked mirror payoff ([`ch10.md#L93`](tianquan-ai-agent/chapters/ch10.md#L93))**:
  > 沈砚盯着那行字，后颈的朱砂擦伤忽然一阵灼痛。他下意识伸手一摸，指尖沾了血。不是他的。他低头看掌心，那半枚裂纹古铜镜不知何时从袖里滑了出来，裂纹间隐隐透红。那点红光跳了一下，正映在掌柜脸上。
