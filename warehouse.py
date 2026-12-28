from pathlib import Path
import os, json, psycopg, time
from psycopg.types.json import Jsonb
from pipeline import root, read, session


def load(s, url):
    with psycopg.connect(url) as db:
        db.execute(Path("sql/schema.sql").read_text())
        with db.cursor() as cur:
            rows = [
                json.loads(x)
                for x in (root / "raw/admission.ndjson").read_text().splitlines()
            ]
            cur.executemany(
                "insert into source_events values (%s,%s,%s) on conflict(id) do update set updated=excluded.updated,payload=excluded.payload where excluded.updated>source_events.updated",
                [(r["id"], r["updated"], Jsonb(r)) for r in rows],
            )
            db.execute("truncate facts,dimensions,mart")
            with cur.copy("copy mart from stdin") as cp:
                for line in (root / "gold.ndjson").read_text().splitlines():
                    r = json.loads(line)
                    cp.write_row(
                        [
                            r[k]
                            for k in "kind hospital department day records total mean latest".split()
                        ]
                    )
            dims = "hospital patient doctor department bed device medication".split()
            with cur.copy(
                "copy dimensions(id,kind,label,updated,valid_to) from stdin"
            ) as cp:
                for row in (
                    read(s, "history")
                    .select("id", "kind", "label", "updated", "valid_to")
                    .toLocalIterator()
                ):
                    cp.write_row(tuple(row))
                for row in (
                    read(s, "silver")
                    .filter(
                        "kind in ('hospital','doctor','department','bed','device','medication')"
                    )
                    .select("id", "kind", "label", "updated")
                    .toLocalIterator()
                ):
                    cp.write_row((*row, None))
            keys = dict(
                db.execute(
                    "select id,sk from dimensions where valid_to is null"
                ).fetchall()
            )
            with cur.copy("copy facts from stdin") as cp:
                for r in (
                    read(s, "silver")
                    .filter(
                        "kind in ('admission','discharge','icu','appointment','lab','billing','pharmacy','bed_event')"
                    )
                    .toLocalIterator()
                ):
                    cp.write_row(
                        [r.id, r.kind, r.ts, r.value]
                        + [keys[r[k]] if r[k] else None for k in dims]
                    )
            for kind in dims:
                db.execute(
                    f"create or replace view dim_{kind} as select * from dimensions where kind='{kind}'"
                )
            for kind in "admission discharge icu appointment lab billing pharmacy bed_event".split():
                db.execute(
                    f"create or replace view fact_{kind} as select * from facts where kind='{kind}'"
                )
            for unit in ("date", "time"):
                db.execute(
                    f"create or replace view dim_{unit} as select distinct ts::{unit} as key from facts"
                )
        assert (
            db.execute("select sum(records) from mart where kind='icu'").fetchone()[0]
            == db.execute("select count(*) from fact_icu").fetchone()[0]
        )
        print(
            db.execute("select version()").fetchone(),
            db.execute("select count(*) from facts").fetchone(),
        )
        for indexed in (False, True):
            if indexed:
                db.execute("create index fact_site on facts(hospital,ts)")
            else:
                db.execute("drop index if exists arogya.fact_site")
            db.execute("analyze facts")
            start = time.perf_counter()
            for _ in range(50):
                db.execute(
                    "select count(*) from facts where hospital=%s and ts<%s",
                    (keys["hospital-0"], "2025-01-01 00:10"),
                ).fetchone()
            print("index", indexed, "mean ms", (time.perf_counter() - start) * 20)
        print("PASS mart reconciliation")


def jdbc(s, url, user, password, since):
    return (
        s.read.jdbc(
            url,
            "arogya.source_events",
            properties={
                "user": user,
                "password": password,
                "driver": "org.postgresql.Driver",
            },
        )
        .filter(
            f"updated > timestamp '{__import__('datetime').datetime.fromisoformat(since)}'"
        )
        .select("payload")
    )


if __name__ == "__main__":
    if "DATABASE_URL" in os.environ:
        load(session(), os.environ["DATABASE_URL"])
    else:
        import tempfile, pgserver

        with tempfile.TemporaryDirectory() as tmp:
            pg = pgserver.get_server(tmp)
            try:
                load(session(), pg.get_uri())
            finally:
                pg.cleanup()
