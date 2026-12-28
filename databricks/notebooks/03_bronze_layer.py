# Databricks notebook source
from pyspark.sql import functions as F
spark.table("arogyastream_demo.landing").withColumn("ingested",F.current_timestamp()).write.format("delta").mode("overwrite").saveAsTable("arogyastream_demo.bronze")
