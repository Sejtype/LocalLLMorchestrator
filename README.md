# Local LLM Orchestrator

Runs on a Raspberry Pi 4. Routes and parallelizes coding tasks across two
LM Studio backends (OpenAI-compatible API).

| name | machine | model | handles |
|------|---------|-------|---------|
| mac  | MacBook Pro M5 16GB | Qwen3.5-14B (MLX) | tests, docs, boilerplate, small_edit |
| pc   | RTX 5060 desktop | Qwen3-Coder-30B-A3B | core_code, reasoning, analysis, debug |

Needs Python 3.11+. Raspberry Pi OS Bookworm ships 3.11, Trixie ships 3.13. Both work.

## 1. Flash the Pi

On your own computer, open Raspberry Pi Imager and choose:

- Device: Raspberry Pi 4
- OS: Raspberry Pi OS Lite (64-bit)
- Settings (gear / "Edit settings"): hostname `orchestrator`, a username and password,
  WiFi if you are not using a cable, and under Services turn on SSH.

Boot the Pi, wait about 2 minutes, then from your computer:

```bash
ssh <user>@orchestrator.local
```

## 2. Install on the Pi

```bash
sudo apt update && sudo apt install -y git
git clone -b claude/happy-goodall-wtjw5f https://github.com/Sejtype/LocalLLMorchestrator.git
cd LocalLLMorchestrator
./setup.sh
nano .env   # set MAC_URL and PC_URL
```

## 3. Prepare the backends

On both the Mac and the PC in LM Studio: Developer tab, start the server,
turn on "Serve on Local Network", and load the model.
Give both machines a fixed IP (DHCP reservation in your router) or the URLs in `.env` break.

## 4. Run

```bash
./run.sh
```

On the Pi itself (second SSH window):

```bash
curl localhost:8000/health
```

From another machine, use the Pi's IP (find it with `hostname -I` on the Pi).
`<hostname>.local` often fails on Windows, so the IP is the safe choice.

```bash
curl http://<pi-ip>:8000/health
```

Expected: `{"mac":{"status":"up","model":"..."},"pc":{"status":"up","model":"..."}}`

## Update

```bash
git pull && ./setup.sh
```

## Tests (optional, dev machine)

```bash
pip install -r requirements-dev.txt && pytest -q
```

## Roadmap

1. Health checks (done)
2. Router: task type to backend
3. Parallel fan-out, one request at a time per backend
4. Pipeline: pc writes code, mac writes tests and docs, with fallback
5. systemd service, logging, auth, public URL through a Cloudflare Tunnel
