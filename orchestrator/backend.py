"""Async client for one OpenAI-compatible backend (LM Studio)."""

import time
from typing import Any

import httpx

from .config import BackendConfig

HEALTH_TIMEOUT = 3.0


class BackendError(Exception):
    def __init__(self, backend: str, message: str):
        super().__init__(f"[{backend}] {message}")
        self.backend = backend


class Backend:
    def __init__(self, cfg: BackendConfig, transport: httpx.AsyncBaseTransport | None = None):
        self.cfg = cfg
        self._client = httpx.AsyncClient(
            base_url=cfg.url,
            timeout=httpx.Timeout(cfg.timeout, connect=5.0),
            transport=transport,
        )

    @property
    def name(self) -> str:
        return self.cfg.name

    async def close(self) -> None:
        await self._client.aclose()

    async def health(self) -> dict[str, Any]:
        """Ping /models. Never raises; returns a status dict."""
        start = time.perf_counter()
        status: dict[str, Any] = {"name": self.name, "role": self.cfg.role, "model": self.cfg.model}
        try:
            r = await self._client.get("/models", timeout=HEALTH_TIMEOUT)
            r.raise_for_status()
            models = [m.get("id") for m in r.json().get("data", [])]
            status.update(ok=True, models=models, model_loaded=self.cfg.model in models)
        except (httpx.HTTPError, ValueError) as e:
            status.update(ok=False, error=f"{type(e).__name__}: {e}")
        status["latency_ms"] = round((time.perf_counter() - start) * 1000)
        return status

    async def chat(self, messages: list[dict], **params: Any) -> dict[str, Any]:
        """POST /chat/completions (non-streaming). Returns the raw OpenAI-style response."""
        payload = {"model": self.cfg.model, "messages": messages, "stream": False}
        payload.update({k: v for k, v in params.items() if v is not None})
        try:
            r = await self._client.post("/chat/completions", json=payload)
        except httpx.HTTPError as e:
            raise BackendError(self.name, f"{type(e).__name__}: {e}") from e
        if r.status_code >= 400:
            raise BackendError(self.name, f"HTTP {r.status_code}: {r.text[:300]}")
        return r.json()
