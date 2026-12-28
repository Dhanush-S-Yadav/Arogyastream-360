import json
from pathlib import Path


def test_specs():
    for mode in ("batch", "kafka"):
        spec = json.loads(Path(f"druid/{mode}.json").read_text())["spec"]
        assert spec["dataSchema"]["timestampSpec"]["column"] == "ts"
        assert not spec["dataSchema"]["granularitySpec"]["rollup"]


def test_frontend():
    if Path("frontend/dist/index.html").exists():
        from backend.app import app
        from fastapi.testclient import TestClient

        response = TestClient(app).get("/")
        assert response.is_success and "/assets/" in response.text
    else:
        import pytest

        pytest.skip("Build frontend first")
