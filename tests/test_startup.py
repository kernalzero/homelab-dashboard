import importlib
import time

from fastapi.testclient import TestClient


def test_discovered_tiles_appear_with_first_data(monkeypatch, tmp_path):
    """Tiles must not wait a whole check interval for the first TrueNAS poll."""
    cfg = tmp_path / "config.yaml"
    cfg.write_text("check_seconds: 60\ntruenas: {url: 'https://nas.lan', api_key: x}\n")
    monkeypatch.delenv("DASHBOARD_DEMO", raising=False)
    monkeypatch.setenv("DASHBOARD_CONFIG", str(cfg))
    import app.main as main
    importlib.reload(main)

    async def slow_fetch(_):
        await main.asyncio.sleep(0.3)
        return {"apps": [{"name": "sonarr", "title": "Sonarr", "url": None, "state": "RUNNING", "update": False}]}

    monkeypatch.setattr(main.truenas, "fetch", slow_fetch)
    with TestClient(main.app) as c:
        deadline = time.time() + 5
        names = []
        while time.time() < deadline and not names:
            names = [s["name"] for s in c.get("/api/state").json()["services"]]
            time.sleep(0.05)
    assert names == ["Sonarr"]
