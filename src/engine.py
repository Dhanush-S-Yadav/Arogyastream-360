import os
from pathlib import Path
from pyspark.sql import SparkSession


def session(stream=False):
    if not os.getenv("JAVA_HOME"):
        import jdk4py

        os.environ["JAVA_HOME"] = str(jdk4py.JAVA_HOME)
    jars = ",".join(str(p.resolve()) for p in Path("jars").glob("*.jar"))
    builder = SparkSession.builder.master("local[2]").appName("ArogyaStream360")
    for key, val in {
        "jars": jars,
        "ui.enabled": "false",
        "ui.showConsoleProgress": "false",
        "driver.memory": "1g",
        "sql.shuffle.partitions": "2",
        "sql.session.timeZone": "UTC",
        "sql.adaptive.enabled": str(not stream).lower(),
        "databricks.delta.snapshotPartitions": "2",
        "sql.extensions": "io.delta.sql.DeltaSparkSessionExtension",
        "sql.catalog.spark_catalog": "org.apache.spark.sql.delta.catalog.DeltaCatalog",
    }.items():
        builder = builder.config("spark." + key, val)
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark
