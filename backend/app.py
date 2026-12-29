import os, json, time
import asyncio
from contextlib import suppress
from backend.live import LiveFeed
from pathlib import Path
from datetime import date
from functools import lru_cache
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row

root = Path(os.getenv("LAKE", "data"))
pool = None


@asynccontextmanager
async def lifespan(app):
    global pool
    if os.getenv("DATABASE_URL"):
        pool = ConnectionPool(
            os.environ["DATABASE_URL"],
            min_size=1,
            max_size=3,
            kwargs={"row_factory": dict_row},
        )
    app.state.live = LiveFeed()
    publisher = asyncio.create_task(app.state.live.run())
    try:
        yield
    finally:
        publisher.cancel()
        with suppress(asyncio.CancelledError):
            await publisher
        if pool:
            pool.close()


app = FastAPI(title="ArogyaStream 360", lifespan=lifespan)
durations = [0, 0.0]


@app.get("/api/v1/live/events")
async def live_events(hospital: str | None = None):
    return app.state.live.stream(hospital)


@app.get("/api/v1/live/snapshot")
async def live_snapshot():
    return app.state.live.sim.snapshot()


@app.middleware("http")
async def observe(request, call_next):
    t = time.monotonic()
    response = await call_next(request)
    durations[0] += 1
    durations[1] += time.monotonic() - t
    return response


def local(name):
    file = root / (name + ".ndjson")
    if name in ("stream/metrics", "benchmarks") and not file.exists() and root in (Path("data/network"), Path("data/krishna")):
        file = root.parent / (name + ".ndjson")
    if not file.exists():
        raise HTTPException(503, "Dataset unavailable")
    return [json.loads(x) for x in file.read_text().splitlines() if x]


@lru_cache(maxsize=2)
def daily_index(path, modified):
    days = {}
    with path.open() as source:
        for line in source:
            row = json.loads(line)
            day = row.get("day") or row["ts"][:10]
            days.setdefault(day, []).append(row)
    return days


def indexed(name):
    path = root / (name + ".ndjson")
    if not path.exists():
        raise HTTPException(503, "Daily reports are unavailable")
    return daily_index(path, path.stat().st_mtime_ns)


@app.get("/api/v1/operations/daily")
def daily(day: date | None = None):
    moves = indexed("occupancy")
    if pool:
        with pool.connection(timeout=3) as db:
            days = sorted({str(r["day"]) for r in db.execute(
                "SELECT DISTINCT day FROM arogya.mart WHERE kind='admission'"
            )} & moves.keys())
            chosen = day.isoformat() if day else (days[-1] if days else None)
            rows = db.execute("SELECT * FROM arogya.mart WHERE day=%s", (chosen,)).fetchall()
    else:
        gold = indexed("gold")
        days = sorted(gold.keys() & moves.keys())
        chosen = day.isoformat() if day else (days[-1] if days else None)
        rows = gold.get(chosen, [])
    if chosen not in days:
        raise HTTPException(404, "No report for that date")
    return {"dates": days, "day": chosen, "rows": rows, "events": moves[chosen]}


@app.get("/health")
def health():
    return {"alive": True}


@app.get("/ready")
def ready():
    if pool:
        with pool.connection(timeout=3) as db:
            db.execute("select 1 from arogya.mart limit 1")
    elif not local("gold"):
        raise HTTPException(503)
    return {"ready": True}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    audit = local("audit")
    last = next((r for r in reversed(audit) if "score" in r), {})
    metrics = dict(
        api_requests_total=durations[0],
        api_seconds_total=durations[1],
        runs=len(audit),
        failures=sum(r["status"] == "failed" for r in audit),
        seconds=last.get("seconds", 0),
        records=last.get("records", 0),
        rejected=last.get("rejected", 0),
        quality=last.get("score", 0),
    )
    if (root / "stream/metrics.ndjson").exists():
        m = local("stream/metrics")[-1]
        metrics.update(stream_ms=m["ms"], stream_rate=m["rate"])
    return "".join(f"arogya_{k} {v}\n" for k, v in metrics.items())


@app.get("/source/admissions")
def source(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=500)):
    return [
        json.loads(x)
        for x in (root / "raw/admission.ndjson")
        .read_text()
        .splitlines()[offset : offset + limit]
    ]


routes = {
    "hospitals": "hospital",
    "operations/overview": None,
    "admissions": "admission",
    "discharges": "discharge",
    "icu/events": "icu",
    "labs/turnaround": "lab",
    "pharmacy/summary": "pharmacy",
    "billing/summary": "billing",
}
files = {
    "beds/occupancy": "occupancy",
    "pipelines/status": "audit",
    "data-quality": "audit",
    "streaming/metrics": "stream/metrics",
    "benchmarks": "benchmarks",
}


def endpoint(route):
    def get(
        hospital: str | None = None,
        department: str | None = None,
        day: date | None = None,
        offset: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=500),
    ):
        if route == "icu/events" and os.getenv("DRUID_URL"):
            sql = 'SELECT hospital, COUNT(*) AS records, AVG("value") AS mean FROM icu'
            params = []
            if hospital:
                sql += " WHERE hospital=?"
                params = [dict(type="VARCHAR", value=hospital)]
            r = httpx.post(
                os.environ["DRUID_URL"] + "/druid/v2/sql",
                json={"query": sql + " GROUP BY hospital", "parameters": params},
                timeout=5,
            )
            if r.is_error:
                raise HTTPException(503, "OLAP unavailable")
            return r.json()[offset : offset + limit]
        filters = {
            k: v
            for k, v in dict(
                kind=routes.get(route),
                hospital=hospital,
                department=department,
                day=str(day) if day else None,
            ).items()
            if v
        }
        if route in routes and pool:
            where = " AND ".join(k + "=%s" for k in filters) or "TRUE"
            with pool.connection(timeout=3) as db:
                return db.execute(
                    "SELECT * FROM arogya.mart WHERE "
                    + where
                    + " ORDER BY hospital,day,kind,department LIMIT %s OFFSET %s",
                    [*filters.values(), limit, offset],
                ).fetchall()
        rows = local(files.get(route, "gold"))
        if route == "data-quality":
            rows = [r for r in rows if "score" in r]
        if route in files and route != "beds/occupancy":
            rows.reverse()
        return [
            r
            for r in rows
            if all(
                (r.get("day", r.get("ts", "")[:10]) if k == "day" else r.get(k)) == v
                for k, v in filters.items()
            )
        ][offset : offset + limit]

    get.__name__ = route.replace("/", "_")
    return get


for route in [*routes, *files]:
    app.get("/api/v1/" + route)(endpoint(route))
if Path("frontend/dist").exists():
    app.mount("/", StaticFiles(directory="frontend/dist", html=True))
