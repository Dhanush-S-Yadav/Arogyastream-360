import json, pytest
from fastapi.testclient import TestClient
from backend.app import app, routes
from generate import generate, SIZES
from checks import check
from pathlib import Path


def test_generation(tmp_path):
    path = tmp_path / "raw"
    sizes = generate(root=path)
    first = (path / "icu.ndjson").read_bytes()
    generate(root=path)
    assert first == (path / "icu.ndjson").read_bytes()
    assert sum(SIZES["large"]) == 7202020
    ids = set()
    rows = []
    for k, n in sizes.items():
        rec = [json.loads(x) for x in (path / (k + ".ndjson")).read_text().splitlines()]
        if k == "ehr":
            rec = [r["entry"][0]["resource"] for r in rec]
        assert len(rec) == n
        rows.extend(rec)
        ids.update(r["id"] for r in rec)
    assert len(ids) == len(rows)
    for row in rows:
        assert all(
            row[key] in ids
            for key in "hospital doctor patient admission department bed device medication".split()
            if row[key]
        )


def test_gate(monkeypatch):
    check()
    monkeypatch.setenv("MIN_SCORE", "1")
    with pytest.raises(ValueError):
        check()


def test_api():
    with TestClient(app) as c:
        for route in routes:
            assert c.get("/api/v1/" + route).json()[0]["records"] > 0
        assert c.get("/ready").is_success
        assert c.get("/api/v1/admissions?limit=0").status_code == 422
        assert c.get("/api/v1/admissions?hospital=bad").json() == []
        assert len(c.get("/api/v1/admissions?limit=1").json()) == 1
        assert "arogya_quality" in c.get("/metrics").text
        assert "patient-" not in c.get("/api/v1/operations/overview").text
        assert c.get("/source/admissions?limit=2").json()[0]["kind"] == "admission"
        assert c.get("/openapi.json").is_success


def test_missing(tmp_path, monkeypatch):
    import backend.app as api

    monkeypatch.setattr(api, "root", tmp_path)
    assert TestClient(app).get("/ready").status_code == 503
