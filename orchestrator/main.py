"""FastAPI entrypoint. Phase 1: health checks + direct chat to a named backend."""

import asyncio
import time
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .backend import Backend, BackendError
from .config import Config, load_config


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    backend: str
    messages: list[Message]
    temperature: float | None = None
    max_tokens: int | None = None


class ChatResponse(BaseModel):
    backend: str
    model: str
    content: str
    usage: dict | None = None
    latency_ms: int


def create_app(config: Config | None = None, transport: httpx.AsyncBaseTransport | None = None) -> FastAPI:
    backends: dict[str, Backend] = {}

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        cfg = config or load_config()
        backends.update({n: Backend(c, transport) for n, c in cfg.backends.items()})
        yield
        await asyncio.gather(*(b.close() for b in backends.values()))

    app = FastAPI(title="Local LLM Orchestrator", lifespan=lifespan)

    @app.get("/health")
    async def health() -> dict:
        results = await asyncio.gather(*(b.health() for b in backends.values()))
        return {"ok": all(r["ok"] for r in results), "backends": results}

    @app.post("/chat", response_model=ChatResponse)
    async def chat(req: ChatRequest) -> ChatResponse:
        backend = backends.get(req.backend)
        if backend is None:
            raise HTTPException(404, f"unknown backend '{req.backend}', have {list(backends)}")
        start = time.perf_counter()
        try:
            data = await backend.chat(
                [m.model_dump() for m in req.messages],
                temperature=req.temperature,
                max_tokens=req.max_tokens,
            )
        except BackendError as e:
            raise HTTPException(502, str(e)) from e
        try:
            content = data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError) as e:
            raise HTTPException(502, f"[{backend.name}] malformed response") from e
        return ChatResponse(
            backend=backend.name,
            model=data.get("model", backend.cfg.model),
            content=content,
            usage=data.get("usage"),
            latency_ms=round((time.perf_counter() - start) * 1000),
        )

    return app
