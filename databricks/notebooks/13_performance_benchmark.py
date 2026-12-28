# Databricks notebook source
import time
for _ in range(3):
    t=time.perf_counter()
    print(spark.sql("SELECT sum(value) FROM arogyastream_demo.silver").first(),time.perf_counter()-t)
