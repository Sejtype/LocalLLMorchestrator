import asyncio

import httpx

from health import check_all

BACKENDS = {
    "mac": {"name": "mac", "base_url": "http://mac:1234", "model": "small", "role": "", "tasks": []},
    "pc": {"name": "pc", "base_url": "http://pc:1234", "model": "big", "role": "", "tasks": []},
    "gpu": {"name": "gpu", "base_url": "http://gpu:1234", "model": "x", "role": "", "tasks": []},
}


def fake(request: httpx.Request) -> httpx.Response:
    host = request.url.host
    if host == "pc":
        raise httpx.ConnectError("refused", request=request)
    if host == "gpu":
        return httpx.Response(200, json={"data": [{"id": "other"}]})
    return httpx.Response(200, json={"data": [{"id": "small"}]})


def test_check_all():
    result = asyncio.run(check_all(BACKENDS, httpx.MockTransport(fake)))
    assert result["mac"] == {"status": "up", "model": "small", "url": "http://mac:1234/v1/models"}
    assert result["gpu"]["model"] is None
    assert "'x' is not loaded" in result["gpu"]["warning"]
    assert result["pc"]["status"] == "down" and result["pc"]["model"] is None
    assert "cannot connect" in result["pc"]["error"]


def test_timeout_hint():
    def slow(request):
        raise httpx.ReadTimeout("slow", request=request)

    result = asyncio.run(check_all({"mac": BACKENDS["mac"]}, httpx.MockTransport(slow)))
    assert "firewall" in result["mac"]["error"]
