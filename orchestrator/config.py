"""Load orchestrator config from a TOML file (stdlib tomllib, no extra deps)."""

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class BackendConfig:
    name: str
    url: str
    model: str
    role: str = ""
    timeout: float = 300.0


@dataclass(frozen=True)
class Config:
    host: str = "0.0.0.0"
    port: int = 8000
    backends: dict[str, BackendConfig] = field(default_factory=dict)


def parse_config(data: dict) -> Config:
    server = data.get("server", {})
    backends = {
        name: BackendConfig(
            name=name,
            url=b["url"].rstrip("/"),
            model=b["model"],
            role=b.get("role", ""),
            timeout=float(b.get("timeout", 300)),
        )
        for name, b in data.get("backends", {}).items()
    }
    if not backends:
        raise ValueError("config has no [backends.*] sections")
    return Config(
        host=server.get("host", "0.0.0.0"),
        port=int(server.get("port", 8000)),
        backends=backends,
    )


def load_config(path: str | os.PathLike | None = None) -> Config:
    path = Path(path or os.environ.get("ORCH_CONFIG", "config.toml"))
    with path.open("rb") as f:
        return parse_config(tomllib.load(f))
