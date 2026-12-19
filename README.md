# Local LLM Orchestrator

Runs on a Raspberry Pi 4. Routes and parallelizes coding tasks across two
LM Studio backends (OpenAI-compatible API).

| name | machine | model | handles |
|------|---------|-------|---------|
| mac  | MacBook Pro M5 16GB | Qwen3.5-14B (MLX) | tests, docs, boilerplate, small_edit |
| pc   | RTX 5060 desktop | Qwen3-Coder-30B-A3B | core_code, reasoning, analysis, debug |

## Run (on the Pi)

```bash
python3.11 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
MAC_URL=http://<mac-ip>:1234 PC_URL=http://<pc-ip>:1234 uvicorn main:app --host 0.0.0.0 --port 8000
curl localhost:8000/health
```

Expected: `{"mac":{"status":"up","model":"..."},"pc":{"status":"up","model":"..."}}`

LM Studio on both machines must have "Serve on Local Network" enabled.

## Tests

```bash
pytest -q
```
