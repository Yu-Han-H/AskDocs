"""D1 冒烟测试：DeepSeek + openai-agents 打通，且自定义 processor 能收到 span。

跑法：
    uv run python -m askdocs.demo
"""

from __future__ import annotations

import asyncio
import json

from agents import Agent, Runner, function_tool
from agents.tracing import Span, Trace, TracingProcessor, set_trace_processors

from .llm import build_model

DOCS = {
    "7天无理由": "签收后 7 个自然日内，商品未拆封、不影响二次销售的，可无理由退货，运费由买家承担。",
    "拆封": "防伪标已拆、吊牌已剪的商品不支持 7 天无理由退货，可走质量问题售后。",
    "换码": "同款同色换码需在签收后 15 天内申请，往返运费各承担一半。",
}


@function_tool
def search_policy(keyword: str) -> str:
    """在售后政策里按关键词检索，返回命中的原文片段。

    Args:
        keyword: 要检索的关键词，例如"7天无理由"、"拆封"、"换码"。
    """
    hits = [f"[{k}] {v}" for k, v in DOCS.items() if keyword in k or keyword in v]
    if not hits:
        return "未命中任何政策条款。"
    return "\n".join(hits)


class PrintProcessor(TracingProcessor):
    """把 span 打到控制台，用于确认链路通。"""

    def on_trace_start(self, trace: Trace) -> None:
        print(f"[trace] start {trace.trace_id}")

    def on_trace_end(self, trace: Trace) -> None:
        print(f"[trace] end   {trace.trace_id}")

    def on_span_start(self, span: Span[object]) -> None:
        data = span.span_data
        print(f"[span ] {type(data).__name__:22s} start")

    def on_span_end(self, span: Span[object]) -> None:
        data = span.span_data
        extra = ""
        if hasattr(data, "name"):
            extra = f" name={data.name}"
        print(f"[span ] {type(data).__name__:22s} end{extra} err={span.error}")

    def shutdown(self) -> None:
        pass

    def force_flush(self) -> None:
        pass


async def main() -> None:
    set_trace_processors([PrintProcessor()])

    agent = Agent(
        name="售后政策助手",
        instructions=(
            "你是电商售后政策助手。回答必须依据 search_policy 检索到的原文，"
            "没有检索到就直说「政策里没有」，不要编造。"
        ),
        tools=[search_policy],
        model=build_model(),
    )

    result = await Runner.run(agent, "防伪标拆了还能 7 天无理由退货吗？", max_turns=6)

    print("\n=== final output ===")
    print(result.final_output)
    usage = result.context_wrapper.usage
    print("\n=== usage ===")
    print(
        json.dumps(
            {
                "requests": usage.requests,
                "input": usage.input_tokens,
                "output": usage.output_tokens,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
