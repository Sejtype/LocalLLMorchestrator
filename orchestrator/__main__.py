"""Run with: python -m orchestrator"""

import uvicorn

from .config import load_config
from .main import create_app


def main() -> None:
    cfg = load_config()
    uvicorn.run(create_app(cfg), host=cfg.host, port=cfg.port)


if __name__ == "__main__":
    main()
