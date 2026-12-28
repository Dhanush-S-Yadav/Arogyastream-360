# Databricks notebook source
# For an uploaded raw file, set source to its full /Volumes/... path.
source = ""
raw = spark.read.text(source).toDF("payload") if source else spark.sql("""SELECT to_json(named_struct('id',concat('icu-',id),'kind','icu','hospital',concat('H',id%2),'department','ICU','value',60+id%25,'ts',timestamp'2025-01-01 00:00:00'+id*interval 1 minute)) payload FROM range(100)""")
raw.write.mode("overwrite").saveAsTable("arogyastream_demo.landing")
display(raw.limit(5))
