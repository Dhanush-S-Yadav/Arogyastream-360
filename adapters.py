"""Land a paginated simulator export atomically."""

from pathlib import Path
import httpx, json, time


def fetch(url, target, client=None):
    client = client or httpx
    offset = 0
    temp = target.with_suffix(".partial")
    with temp.open("w") as out:
        while True:
            for attempt in range(3):
                try:
                    rows = (
                        client.get(url, params={"offset": offset, "limit": 50})
                        .raise_for_status()
                        .json()
                    )
                    break
                except httpx.HTTPError:
                    if attempt == 2:
                        raise
                    time.sleep(2**attempt)
            if not rows:
                break
            for row in rows:
                print(json.dumps(row), file=out)
            offset += len(rows)
    temp.replace(target)
    return offset


if __name__ == "__main__":
    print(fetch("http://127.0.0.1:8000/source/admissions", Path("data/raw/api.ndjson")))
