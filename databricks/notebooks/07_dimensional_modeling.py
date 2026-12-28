# Databricks notebook source
spark.sql("CREATE OR REPLACE TABLE arogyastream_demo.dim_hospital AS SELECT DISTINCT hospital, sha2(hospital,256) sk FROM arogyastream_demo.silver")
display(spark.sql("SELECT sk,id,ts,value FROM arogyastream_demo.silver JOIN arogyastream_demo.dim_hospital USING(hospital) LIMIT 10"))
