"""Backend definitions. Override with MAC_URL / PC_URL / MAC_MODEL / PC_MODEL env vars (.env) instead of editing this file."""

import os
from typing import TypedDict


def normalize_url(raw: str) -> str:
    """Forgive common .env typos: missing http://, trailing slash or /v1."""
    url = raw.strip().rstrip("/")
    if url.endswith("/v1"):
        url = url[:-3]
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    return url


class Backend(TypedDict):
    name: str
    base_url: str
    model: str
    role: str
    tasks: list[str]


BACKENDS: dict[str, Backend] = {
    "mac": {
        "name": "mac",
        "base_url": normalize_url(os.environ.get("MAC_URL", "http://192.168.1.20:1234")),
        "model": os.environ.get("MAC_MODEL", "huihui-qwen3.5-9b-abliterated"),
        "role": "fast light tasks",
        "tasks": ["tests", "docs", "boilerplate", "small_edit"],
    },
    "pc": {
        "name": "pc",
        "base_url": normalize_url(os.environ.get("PC_URL", "http://192.168.1.30:1234")),
        "model": os.environ.get("PC_MODEL", "qwen3-coder-30b-a3b-abliterated"),
        "role": "heavy reasoning",
        "tasks": ["core_code", "reasoning", "analysis", "debug"],
    },
}

HEALTH_TIMEOUT = 3.0  # seconds
