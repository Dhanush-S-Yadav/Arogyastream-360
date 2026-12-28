# Databricks notebook source
display(spark.sql("""WITH revisions AS (SELECT * FROM VALUES ('p1','A',DATE'2025-01-01'),('p1','B',DATE'2025-03-01') t(id,region,valid_from)) SELECT *,lead(valid_from) OVER(PARTITION BY id ORDER BY valid_from) valid_to FROM revisions"""))
