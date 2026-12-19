import httpx
from fastapi.testclient import TestClient

from orchestrator.config import parse_config
from orchestrator.main import create_app

CONFIG = parse_config({
    "backends": {
        "mac": {"url": "http://mac:1234/v1/", "model": "small"},
        "pc": {"url": "http://pc:1234/v1", "model": "big"},
    }
})


def fake_lmstudio(request: httpx.Request) -> httpx.Response:
    host = request.url.host
    if host == "pc":
        raise httpx.ConnectError("refused", request=request)
    if request.url.path == "/v1/models":
        return httpx.Response(200, json={"data": [{"id": "small"}]})
    if request.url.path == "/v1/chat/completions":
        body = request.read().decode()
        assert '"model":"small"' in body.replace(" ", "")
        return httpx.Response(200, json={
            "model": "small",
            "choices": [{"message": {"role": "assistant", "content": "hi from mac"}}],
            "usage": {"total_tokens": 5},
        })
    return httpx.Response(404)


def client() -> TestClient:
    return TestClient(create_app(CONFIG, httpx.MockTransport(fake_lmstudio)))


def test_config_strips_trailing_slash():
    assert CONFIG.backends["mac"].url == "http://mac:1234/v1"


def test_health_reports_each_backend():
    with client() as c:
        body = c.get("/health").json()
    by_name = {b["name"]: b for b in body["backends"]}
    assert body["ok"] is False
    assert by_name["mac"]["ok"] and by_name["mac"]["model_loaded"]
    assert not by_name["pc"]["ok"] and "ConnectError" in by_name["pc"]["error"]


def test_chat_ok():
    with client() as c:
        r = c.post("/chat", json={"backend": "mac", "messages": [{"role": "user", "content": "hi"}]})
    assert r.status_code == 200
    assert r.json()["content"] == "hi from mac"


def test_chat_backend_down_is_502():
    with client() as c:
        r = c.post("/chat", json={"backend": "pc", "messages": [{"role": "user", "content": "hi"}]})
    assert r.status_code == 502


def test_chat_unknown_backend_is_404():
    with client() as c:
        r = c.post("/chat", json={"backend": "nope", "messages": []})
    assert r.status_code == 404
