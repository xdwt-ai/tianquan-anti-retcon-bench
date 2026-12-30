<div align="center">

# TianQuan Anti-Retcon Bench（天权AI智能体长篇一致性评测基准）

**面向天权AI智能体与纯多轮对话基线的公开、可复现长篇叙事一致性评测基准，重点检验跨章状态追踪、知识边界隔离与伏笔回收。**

[![Code License](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Dataset License](https://img.shields.io/badge/dataset-CC--BY--NC--SA--4.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](pyproject.toml)

[English README](README.md) · [评测协议](docs/protocol.md) · [完整评分表](results/scorecard.md) · [方法论与局限](docs/methodology-and-limitations.md)

</div>

---

## 简介

单章生成评测往往无法暴露长篇连载中最致命的结构性错误：已故角色复活、不可逆伤残复原、一次性道具重复使用、货币与路程算术冲突、角色信息差泄露，以及伏笔遗忘。

**TianQuan Anti-Retcon Bench** 基于固定的 10 章中文原创数据集 `white-candle-v1`（《白烛巡夜》，约 2.3 万汉字），通过 **12 项客观一致性探针** 与 **确定性自动卫生检查** 进行量化对比。参考评测在控制同一底层模型变量的前提下，对比 **天权AI智能体（`0.3.2`）** 与 **纯多轮对话基线** 的跨章表现差异。

本仓库由 **[星动维图 AI（`xdwt-ai`）](https://github.com/xdwt-ai)** 维护。

## 参考结果总览（`white-candle-v1`）

| 指标 | `direct-chat-baseline` | `tianquan-ai-agent`（天权AI智能体） |
| --- | ---: | ---: |
| **工作流类型** | 纯多轮对话基线 | 天权AI智能体（`0.3.2`） |
| **完成章数** | 10 / 10 | 10 / 10 |
| **总汉字数** | 23,104 | **23,290** |
| **章均 / 中位数汉字** | 2,310 / 2,298 | **2,329 / 2,394** |
| **一致性探针（通过 / 轻偏 / 失败）** | 6 / 0 / 6 | **10 / 2 / 0** |
| **现代时代穿帮词** | 1（`尼龙`） | **0** |
| **孤立英文 Token** | 1（`local`） | **0** |
| **繁体泄漏 / 格式标签泄漏 / AI 套话** | 0 / 0 / 0 | **0 / 0 / 0** |
| **单章首稿平均耗时** | 28.7 秒 | 61.1 秒 |

逐条带行号原句引用的完整评分见 [`results/scorecard.md`](results/scorecard.md)。包括常规长章（2,400–3,000 字目标）首稿偏短、回忆提及已故角色触发的 1 次保守误报、第 7 章单场人设微软化及局部细节瑕疵在内的已知局限，详见 [`docs/methodology-and-limitations.md`](docs/methodology-and-limitations.md)。

## 快速开始

命令行工具仅依赖 Python 标准库（Python 3.10+，零三方运行时依赖）。

```bash
# 1. 校验数据集、统一元数据 schema 与探针判定文件
PYTHONPATH=src python -m tianquan_bench validate

# 2. 对指定运行目录重新执行确定性指标扫描
PYTHONPATH=src python -m tianquan_bench score results/direct-chat-baseline
PYTHONPATH=src python -m tianquan_bench score results/tianquan-ai-agent

# 3. 打印并排汇总表
PYTHONPATH=src python -m tianquan_bench compare

# 4. 运行单元测试
PYTHONPATH=src python -m unittest discover -s tests -v
```

### 复现纯多轮对话基线

通过标准环境变量配置任意兼容 OpenAI 或 Anthropic 协议的接口端点：

```bash
export LLM_BASE_URL="https://api.example.com/v1"
export LLM_API_KEY="your-api-key"
export LLM_MODEL="your-model-name"
export LLM_API_FORMAT="openai"   # 或 "anthropic"

PYTHONPATH=src python -m tianquan_bench run --smoke
PYTHONPATH=src python -m tianquan_bench run --max-chapters 10 --output-dir results/my-baseline
```

## 仓库结构

- `.github/workflows/ci.yml`：CI 自动运行单测、schema 校验与对比汇总
- `datasets/white-candle-v1/`：世界观圣经、12 项机器可读探针与 10 章标准提示词
- `docs/`：评测协议、方法论与局限说明、外部提交指南
- `results/`：评分表、汇总 JSON 及统一 schema 的完整 20 章原始正文（`direct-chat-baseline/` 与 `tianquan-ai-agent/`）
- `src/tianquan_bench/`：零依赖 CLI、确定性扫描器、校验器与基线运行器
- `tests/`：基于标准库 `unittest` 的自动化测试

## 治理与贡献

欢迎提交可复现的评测结果，详见 [`docs/contributing-runs.md`](docs/contributing-runs.md)。组织级社区规范（行为准则、安全策略、PR 规范与 DCO `Signed-off-by` 要求）统一维护于 [`xdwt-ai/.github`](https://github.com/xdwt-ai/.github)。

## 许可证

- **代码**（`src/`、`tests/`、`pyproject.toml`、`.github/`）：[Apache-2.0](LICENSE)
- **数据集与评测样本**（`datasets/`、`docs/`、`results/`）：[CC BY-NC-SA 4.0](LICENSE)

---

<div align="center">

**[星动维图官网](https://www.xingdongweitu.com)** · **[天权AI智能体](https://tianquan.xingdongweitu.com/home?utm_source=github&utm_medium=oss_benchmark&utm_campaign=exp01_anti_retcon&utm_content=readme_zh)** · **[xdwt-ai 组织](https://github.com/xdwt-ai)**

</div>
