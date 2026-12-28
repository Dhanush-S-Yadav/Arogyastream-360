from fastapi.testclient import TestClient
from backend.app import app
from adapters import fetch
import json


def test_rest(tmp_path):
    target = tmp_path / "source.ndjson"
    count = fetch("/source/admissions", target, TestClient(app))
    assert count == 80
    assert (
        len({json.loads(line)["id"] for line in target.read_text().splitlines()}) == 80
    )
