from backend.live import Simulation
from backend.app import app
from fastapi.testclient import TestClient

def test_live_network():
    sim = Simulation(seed=42)
    for _ in range(1000):
        sim.tick()
        assert all(0 <= r["occupied"] <= r["capacity"] for r in sim.sites)
    assert len(sim.sites) == len({s["city"] for s in sim.sites}) == 20
    assert len(sim.events) == 200
    for s in sim.sites:
        assert s["opening"] + s["admissions"] - s["discharges"] == s["occupied"]
        assert s["admissions"] + s["discharges"] + s["labs"] + s["readings"] == s["events"] == 200

def test_live_snapshot():
    with TestClient(app) as client:
        frame = client.get("/api/v1/live/snapshot").json()
        assert len(frame["sites"]) == 20
        assert frame["events"][0]["seq"] == frame["seq"]
