"""Ping each backend's /v1/models concurrently."""

import asyncio

import httpx

from config import BACKENDS, HEALTH_TIMEOUT, Backend


def _pick_model(backend: Backend, ids: list[str]) -> str | None:
    """Prefer the configured model if listed, else whatever is listed first."""
    if backend["model"] in ids:
        return backend["model"]
    return ids[0] if ids else None


async def check_backend(client: httpx.AsyncClient, backend: Backend) -> dict:
    try:
        r = await client.get(f"{backend['base_url']}/v1/models", timeout=HEALTH_TIMEOUT)
        r.raise_for_status()
        ids = [m["id"] for m in r.json().get("data", [])]
    except (httpx.HTTPError, ValueError, KeyError):
        return {"status": "down", "model": None}
    return {"status": "up", "model": _pick_model(backend, ids)}


async def check_all(
    backends: dict[str, Backend] = BACKENDS,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, dict]:
    async with httpx.AsyncClient(transport=transport) as client:
        results = await asyncio.gather(*(check_backend(client, b) for b in backends.values()))
    return dict(zip(backends, results))
