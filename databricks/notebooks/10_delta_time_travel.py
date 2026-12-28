# Databricks notebook source
v=spark.sql("DESCRIBE HISTORY arogyastream_demo.sandbox").first().version
for i in (v-1,v):
    display(spark.sql(f"SELECT sum(value) FROM arogyastream_demo.sandbox VERSION AS OF {i}"))
