"""FastAPI 入口（当前只有健康检查，D9 起接 /chat/stream）。"""

from __future__ import annotations

from fastapi import FastAPI

app = FastAPI(title="AskDocs", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
