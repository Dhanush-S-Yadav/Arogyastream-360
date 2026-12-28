# Databricks notebook source
from pyspark.sql import functions as F
df=spark.table("arogyastream_demo.bronze").select(F.from_json("payload","id string,kind string,hospital string,department string,value double,ts timestamp").alias("event")).select("event.*")
df.filter("id is not null AND ts is not null AND value > 0").dropDuplicates(["id"]).write.mode("overwrite").saveAsTable("arogyastream_demo.silver")
