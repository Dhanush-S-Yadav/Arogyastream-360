"""Local-only integration test. Use a fresh temporary cluster."""

import tempfile, socket, os, subprocess, secrets, statistics, time
from pathlib import Path
import pgserver, psycopg
from fastapi.testclient import TestClient
from backend.app import app
from warehouse import session, load, jdbc


def test():
    binaries = Path(pgserver.__file__).parent / "pginstall/bin"
    with tempfile.TemporaryDirectory() as tmp:
        pw = secrets.token_hex(24)
        file = Path(tmp) / "pw"
        file.write_text(pw)
        db = Path(tmp) / "cluster"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        subprocess.run(
            [
                binaries / "initdb",
                "-D",
                db,
                "-U",
                "demo",
                "--auth=scram-sha-256",
                "--pwfile",
                file,
                "--encoding=UTF8",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        file.unlink()
        ctl = [binaries / "pg_ctl", "-D", db]
        subprocess.run(
            ctl
            + [
                "-l",
                tmp + "/pg.log",
                "-o",
                f"-h 127.0.0.1 -k {tmp} -p {port}",
                "-w",
                "start",
            ],
            check=True,
        )
        try:
            url = f"postgresql://demo:{pw}@127.0.0.1:{port}/postgres"
            s = session()
            load(s, url)
            frame = jdbc(
                s,
                f"jdbc:postgresql://127.0.0.1:{port}/postgres",
                "demo",
                pw,
                "2024-12-31",
            )
            assert frame.count() == 80
            assert (
                jdbc(
                    s,
                    f"jdbc:postgresql://127.0.0.1:{port}/postgres",
                    "demo",
                    pw,
                    "2026-01-01",
                ).count()
                == 0
            )
            os.environ["DATABASE_URL"] = url
            with TestClient(app) as client:
                assert client.get("/ready").is_success
                assert (
                    sum(
                        r["records"]
                        for r in client.get(
                            "/api/v1/icu/events?hospital=hospital-0"
                        ).json()
                    )
                    == 1000
                )
            with psycopg.connect(url) as conn:
                samples = []
                for _ in range(6):
                    t = time.perf_counter()
                    result = conn.execute(
                        "select d.id,count(*),avg(f.value) from arogya.fact_icu f join arogya.dim_hospital d on f.hospital=d.sk group by d.id order by d.id"
                    ).fetchall()
                    samples.append(1000 * (time.perf_counter() - t))
                print(result, "median ms", statistics.median(samples[1:]))
            print("PASS JDBC incremental and FastAPI PostgreSQL")
        finally:
            subprocess.run(ctl + ["-w", "stop"], check=True)


if __name__ == "__main__":
    test()
