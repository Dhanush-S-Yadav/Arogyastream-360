import json, time, os, sys, uuid
from pathlib import Path
from datetime import datetime, timedelta, timezone
from kafka import KafkaProducer, KafkaConsumer
from kafka.admin import KafkaAdminClient, NewTopic
from src.engine import session
from pyspark.sql import functions as F

broker = os.getenv("BROKER", "127.0.0.1:9092")
topics = [
    "healthcare." + x
    for x in "patient.admissions patient.discharges patient.transfers icu.vitals bed.events lab.results pharmacy.events billing.events curated.operations deadletter".split()
]
base = Path(os.getenv("STREAM_ROOT", "data/stream")).resolve()


def setup():
    admin = KafkaAdminClient(bootstrap_servers=broker)
    existing = admin.list_topics()
    new = [NewTopic(t, 2, 1) for t in topics if t not in existing]
    if new:
        admin.create_topics(new)
    admin.close()


def produce(n=10, rate=0, fixtures=False):
    p = KafkaProducer(
        bootstrap_servers=broker,
        retries=5,
        acks="all",
        value_serializer=lambda x: json.dumps(x).encode(),
    )
    now = datetime.now(timezone.utc) - timedelta(minutes=22)
    for i in range(n):
        t = datetime.now(timezone.utc)
        if fixtures:
            t = now + timedelta(seconds=i * 120 if i != 1 else -1)
        row = dict(
            id=str(uuid.uuid4()),
            ts=t.isoformat(),
            hospital="hospital-" + str(i % 2),
            value=70 + i % 20,
            version=1,
            ingested=datetime.now(timezone.utc).isoformat(),
        )
        p.send(topics[3], row, key=row["hospital"].encode()).get(timeout=15)
        if fixtures and i == 0:
            p.send(topics[3], row, key=b"hospital-0")
        if rate:
            time.sleep(1 / rate)
    if fixtures:
        p.send(topics[3], {"broken": True})
        p.send(
            topics[3], dict(row, id="late", ts=(now - timedelta(hours=2)).isoformat())
        )
    p.close()


def replay(limit=100, rate=0):
    kinds = "admission discharge transfer icu bed_event lab pharmacy billing".split()
    p = KafkaProducer(
        bootstrap_servers=broker,
        retries=5,
        acks="all",
        value_serializer=lambda x: json.dumps(x).encode(),
    )
    try:
        for k, topic in zip(kinds, topics):
            with Path(f"data/raw/{k}.ndjson").open() as source:
                for i, line in enumerate(source):
                    if i >= limit:
                        break
                    r = json.loads(line)
                    now = datetime.now(timezone.utc).isoformat()
                    r.update(source_ts=r["ts"], ts=now, ingested=now)
                    p.send(topic, r, key=r["hospital"].encode()).get(timeout=15)
                    if rate:
                        time.sleep(1 / rate)
    finally:
        p.close()


def verify_topic(topic, n):
    from kafka import TopicPartition

    c = KafkaConsumer(
        bootstrap_servers=broker,
        group_id=None,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        consumer_timeout_ms=3000,
    )
    try:
        parts = [
            TopicPartition(topic, i) for i in sorted(c.partitions_for_topic(topic))
        ]
        c.assign(parts)
        c.seek_to_beginning(*parts)
        assert sum(c.end_offsets(parts).values()) == n
        rows = [json.loads(r.value) for r in c]
        assert len(rows) == n, (topic, len(rows), n)
        print("PASS", topic, len(rows), flush=True)
    finally:
        c.close()


def job(s, mode="clean", finite=True):
    raw = (
        s.readStream.format("kafka")
        .option("kafka.bootstrap.servers", broker)
        .option("subscribe", topics[3])
        .option("startingOffsets", "earliest")
        .option("maxOffsetsPerTrigger", 500)
        .load()
    )
    parsed = (
        raw.selectExpr("cast(value as string) payload", "timestamp arrived")
        .select(
            "*",
            F.from_json(
                "payload",
                "id string, ts timestamp, hospital string, value double, version int",
            ).alias("r"),
        )
        .select("*", "r.*")
        .drop("r")
    )
    valid = F.coalesce(
        F.expr(
            "id is not null and ts is not null and hospital is not null and value>0 and version=1 and ts>=arrived-interval 30 minutes and ts<=arrived+interval 1 minute"
        ),
        F.lit(False),
    )
    clean = (
        parsed.filter(valid)
        .withWatermark("ts", "10 minutes")
        .dropDuplicatesWithinWatermark(["id"])
    )
    if mode in ("sliding", "tumbling", "curated"):
        clean = s.readStream.format("delta").load(str(base / "clean"))
    output = clean
    if mode in ("sliding", "tumbling"):
        output = (
            clean.withWatermark("ts", "10 minutes")
            .groupBy(
                F.window(
                    "ts", "5 minutes", "1 minute" if mode == "sliding" else "5 minutes"
                ),
                "hospital",
            )
            .agg(F.count("*").alias("records"), F.avg("value").alias("mean"))
        )
    if mode == "deadletter":
        output = parsed.filter(~valid)
    if mode in ("deadletter", "curated"):
        writer = (
            output.selectExpr("hospital as key", "to_json(struct(*)) as value")
            .writeStream.format("kafka")
            .option("kafka.bootstrap.servers", broker)
            .option("topic", topics[-1 if mode == "deadletter" else -2])
        )
    else:
        writer = output.writeStream.format("delta").option("path", str(base / mode))
    writer = writer.option("checkpointLocation", str(base / "checkpoints" / mode))
    q = (
        writer.trigger(availableNow=True)
        if finite
        else writer.trigger(processingTime="10 seconds")
    ).start()
    q.awaitTermination()
    with (base / "metrics.ndjson").open("a") as f:
        for m in q.recentProgress:
            print(
                json.dumps(
                    dict(
                        mode=mode,
                        records=m["numInputRows"],
                        rate=m["processedRowsPerSecond"],
                        ms=m["durationMs"].get("triggerExecution"),
                        at=m["timestamp"],
                    )
                ),
                file=f,
            )


if __name__ == "__main__":
    mode = sys.argv[1]
    setup()
    if mode == "produce":
        while True:
            produce(int(os.getenv("EVENTS", "100")), float(os.getenv("RATE", "5")))
            if "--live" not in sys.argv:
                break
    elif mode == "replay":
        replay(int(os.getenv("EVENTS", "100")), float(os.getenv("RATE", "5")))
    elif mode == "consume":
        for r in KafkaConsumer(
            topics[-2],
            bootstrap_servers=broker,
            group_id="arogya-demo",
            auto_offset_reset="earliest",
            consumer_timeout_ms=5000,
        ):
            print(r.value.decode())
    elif mode == "test":
        s = session(True)
        produce(12, fixtures=True)
        job(s)
        count = lambda: s.read.format("delta").load(str(base / "clean")).count()
        assert count() == 12, count()
        job(s)
        assert count() == 12
        produce(2)
        job(s)
        assert count() == 14
        print("restart count", count(), flush=True)
        for name in ["deadletter", "tumbling", "sliding", "curated"]:
            job(s, name)
        for name in ("tumbling", "sliding"):
            assert s.read.format("delta").load(str(base / name)).count() > 0
        verify_topic(topics[-2], 14)
        verify_topic(topics[-1], 2)
        replay(1)
        verify_topic(topics[0], 1)
        print("PASS stream checkpoint, windows and routing")
    else:
        job(session(True), mode, "--live" not in sys.argv)
