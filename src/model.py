from pyspark.sql import functions as F, Window
from pyspark.sql.types import StructType, StringType
from generate import FIELDS

C = F.col
schema = StructType()
for field in FIELDS:
    schema.add(field, StringType())


def parse(raw):
    nested = (
        "entry array<struct<resource:struct<"
        + ",".join(f + " string" for f in FIELDS)
        + ">>>"
    )
    objects = F.from_json("payload", nested).entry.resource
    frame = raw.withColumn(
        "r",
        F.explode_outer(F.coalesce(objects, F.array(F.from_json("payload", schema)))),
    )
    return (
        frame.select("*", "r.*")
        .drop("r")
        .withColumn("ts", F.to_timestamp("ts"))
        .withColumn("updated", F.to_timestamp("updated"))
        .withColumn("value", C("value").cast("double"))
    )


def validate(df, kinds):
    facts = "appointment admission ehr lab pharmacy billing bed_event icu discharge transfer claim".split()
    refs = (
        df.filter(
            C("kind").isin(
                "hospital",
                "patient",
                "admission",
                "doctor",
                "department",
                "bed",
                "device",
                "medication",
            )
        )
        .select("id", "ts", "hospital", "patient", "kind")
        .distinct()
    )
    checked = df
    fail = (
        F.when(C("kind").isNull(), "malformed")
        .when(C("id").isNull(), "missing_id")
        .when(
            ~C("kind").isin(kinds)
            | ~F.coalesce(C("version").isin("1", "2"), F.lit(False)),
            "schema",
        )
        .when(
            F.size(
                F.array_except(
                    F.json_object_keys("payload"),
                    F.array(*[F.lit(f) for f in FIELDS + ["entry", "resourceType"]]),
                )
            )
            > 0,
            "drift",
        )
        .when(C("ts").isNull() | C("updated").isNull(), "timestamp")
        .when(C("value").isNull() | (C("value") <= 0) | F.isnan("value"), "value")
    )
    for (
        key
    ) in "hospital patient admission doctor department bed device medication".split():
        required = {
            "hospital": F.lit(True),
            "department": F.lit(True),
            "device": C("kind") == "icu",
            "medication": C("kind") == "pharmacy",
            "admission": C("kind").isin(facts) & (C("kind") != "appointment"),
        }.get(key, C("kind").isin(facts))
        cols = [C("id").alias("ref_" + key)]
        if key == "admission":
            cols.extend(
                [
                    C("ts").alias("start"),
                    C("hospital").alias("site"),
                    C("patient").alias("person"),
                ]
            )
        lookup = (
            refs.filter(C("kind") == key).select(*cols).dropDuplicates(["ref_" + key])
        )
        checked = checked.join(
            F.broadcast(lookup) if key not in ("admission", "patient") else lookup,
            C(key) == C("ref_" + key),
            "left",
        )
        fail = fail.when(required & C("ref_" + key).isNull(), "bad_" + key)
    rank = Window.partitionBy("id", "updated").orderBy("file", "payload")
    return (
        checked.withColumn("rn", F.row_number().over(rank))
        .withColumn(
            "reason",
            fail.when(
                (C("start") > C("ts"))
                | (C("site") != C("hospital"))
                | (C("person") != C("patient")),
                "sequence",
            ).when(C("rn") > 1, "duplicate"),
        )
        .select(*df.columns, "reason")
    )


def history(rows):
    w = Window.partitionBy("id").orderBy("updated")
    return (
        rows.filter("kind='patient'")
        .withColumn("valid_to", F.lead("updated").over(w))
        .withColumn("current", C("valid_to").isNull())
    )


def aggregate(rows):
    return rows.groupBy(
        "kind", "hospital", "department", F.to_date("ts").alias("day")
    ).agg(
        F.count("*").alias("records"),
        F.sum("value").alias("total"),
        F.avg("value").alias("mean"),
        F.max("ts").alias("latest"),
    )
