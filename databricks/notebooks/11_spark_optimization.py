# Databricks notebook source
from pyspark.sql.functions import broadcast
spark.table("arogyastream_demo.silver").join(broadcast(spark.table("arogyastream_demo.dim_hospital")),"hospital").explain("formatted")
