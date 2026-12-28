# Databricks notebook source
spark.sql("CREATE OR REPLACE TABLE arogyastream_demo.sandbox USING DELTA AS SELECT * FROM arogyastream_demo.silver")
spark.sql("""MERGE INTO arogyastream_demo.sandbox t USING (SELECT min(id) id FROM arogyastream_demo.silver) s ON t.id=s.id WHEN MATCHED THEN UPDATE SET value=t.value+1""")
