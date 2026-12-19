# Local LLM Orchestrator

Runs on a Raspberry Pi 4. Routes and parallelizes coding tasks across two
LM Studio backends (OpenAI-compatible API).

| name | machine | model | role |
|------|---------|-------|------|
| mac  | MacBook Pro M5 16GB | Qwen3.5-14B (MLX) | light: tests, docs, boilerplate |
| pc   | RTX 5060 desktop | Qwen3-Coder-30B-A3B | heavy: core code, reasoning |

## Setup

```bash
python3.11 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
cp config.example.toml config.toml   # set IPs + model ids
python -m orchestrator
```

On each machine, LM Studio's server must listen on the network (not only localhost).
Model ids in `config.toml` must match `curl http://<ip>:1234/v1/models`.

## Phase 1 API

- `GET /health` reachability, latency and whether the configured model is loaded, per backend.
- `POST /chat` `{"backend": "mac"|"pc", "messages": [...], "temperature"?, "max_tokens"?}`

```bash
curl localhost:8000/health
curl localhost:8000/chat -H 'content-type: application/json' \
  -d '{"backend":"pc","messages":[{"role":"user","content":"write fizzbuzz in python"}]}'
```

## Tests

```bash
pytest -q
```
