"""DeepSeek 模型接入。

DeepSeek 是 OpenAI 兼容接口，但只支持 chat/completions（不支持 Responses API），
所以这里显式构造 OpenAIChatCompletionsModel，而不是用 SDK 的默认 provider。

注意：不要调 `set_tracing_disabled(True)`——它会把 trace provider 整个关掉，
自定义 TracingProcessor 也收不到 span。要"不上报到 OpenAI"，
应该用 `set_trace_processors([...])` 把默认的 BackendSpanExporter 换掉。
"""

from __future__ import annotations

from agents import OpenAIChatCompletionsModel
from openai import AsyncOpenAI

from .config import settings


def build_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        base_url=settings.deepseek_base_url,
        api_key=settings.deepseek_api_key,
        timeout=60.0,
        max_retries=2,
    )


def build_model() -> OpenAIChatCompletionsModel:
    return OpenAIChatCompletionsModel(
        model=settings.deepseek_model,
        openai_client=build_client(),
    )
