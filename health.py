"""Ping each backend's /v1/models concurrently."""

import asyncio

import httpx

from config import BACKENDS, HEALTH_TIMEOUT, Backend


def _down(url: str, error: str) -> dict:
    return {"status": "down", "model": None, "url": url, "error": error}


async def check_backend(client: httpx.AsyncClient, backend: Backend) -> dict:
    """Returns {"status", "model", "url"}. Adds "error" when down, "warning" when
    the server is up but the configured model is not loaded."""
    url = f"{backend['base_url']}/v1/models"
    try:
        r = await client.get(url, timeout=HEALTH_TIMEOUT)
        r.raise_for_status()
        ids = [m["id"] for m in r.json().get("data", [])]
    except httpx.TimeoutException:
        return _down(url, f"timeout after {HEALTH_TIMEOUT}s: wrong IP or firewall blocking")
    except httpx.ConnectError as e:
        return _down(url, f"cannot connect ({e}): server off, wrong port or localhost only")
    except (httpx.HTTPError, ValueError, KeyError) as e:
        return _down(url, f"{type(e).__name__}: {e}")
    if backend["model"] in ids:
        return {"status": "up", "model": backend["model"], "url": url}
    return {
        "status": "up",
        "model": None,
        "url": url,
        "warning": f"'{backend['model']}' is not loaded. Server has: {ids}",
    }


async def check_all(
    backends: dict[str, Backend] = BACKENDS,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, dict]:
    async with httpx.AsyncClient(transport=transport) as client:
        results = await asyncio.gather(*(check_backend(client, b) for b in backends.values()))
    return dict(zip(backends, results))
