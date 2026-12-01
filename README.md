# AskDocs

电商运营知识库 Agent —— 基于 [`openai-agents-python`](https://github.com/openai/openai-agents-python) **0.26.1** 的二次开发。

> 状态：开发中（D1 完成：DeepSeek 接入 + agent 冒烟 + 自定义 TracingProcessor 打通）

## 它解决什么

运营同学的问题一半在文档里（售后政策、尺码指南、平台规则），一半在多跳推理里（"拆了吊牌还能不能退"需要同时命中两条政策）。AskDocs 让 agent **自己决定查几次、查什么**，每条结论必须挂原文引用，查不到就拒答。

## 技术要点

| 能力 | 实现 | 用到的 SDK 扩展点 |
|---|---|---|
| 多跳检索 | 改问 → 检索 → 判断充分性 → 再检索 | `Runner` 循环 + `function_tool` |
| 结果隔离 | 长文档交给子 agent 汇总 | `handoff` |
| 多轮指代 | 会话历史 | `Session`（Redis 后端） |
| 敏感导出 | 人工审批 + 跨进程续跑 | `needs_approval` + `RunState` |
| 检索可观测 | span 落 Postgres | `TracingProcessor` + `custom_span` |
| 越权过滤 | 文档 ACL | tool guardrail |

## 快速开始

```bash
docker compose up -d           # redis + postgres
cp .env.example .env           # 填 DEEPSEEK_API_KEY
uv sync
uv run python -m askdocs.demo
```

## 目录

```
src/askdocs/
├─ config.py      # 配置（pydantic-settings）
├─ llm.py         # DeepSeek 模型接入
└─ demo.py        # 冒烟：一个工具 + 一条 trace
```

## 已知坑（写代码时踩过的）

1. `set_tracing_disabled(True)` 会把整个 trace provider 关掉，**自定义 processor 也收不到 span**；要"不上报 OpenAI"应该用 `set_trace_processors([...])` 替换默认 processor。
2. DeepSeek 默认开启 thinking，工具调用后需要回传 `reasoning_content`；SDK 对 `deepseek*` 模型默认已开启 replay（`default_should_replay_reasoning_content`）。
3. `RunResult` 上没有 `usage`，用量在 `result.context_wrapper.usage`。
