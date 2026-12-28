# Databricks notebook source
from pyspark.sql import functions as F
C=F.col
def aggregate(rows):
    return rows.groupBy("kind","hospital","department",F.to_date("ts").alias("day")).agg(
        F.count("*").alias("records"),F.sum("value").alias("total"),F.avg("value").alias("mean"),F.max("ts").alias("latest"))
aggregate(spark.table("arogyastream_demo.silver")).write.mode("overwrite").saveAsTable("arogyastream_demo.gold")
display(spark.table("arogyastream_demo.gold"))
