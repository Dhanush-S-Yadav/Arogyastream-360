# Databricks notebook source
spark.sql("CREATE SCHEMA IF NOT EXISTS arogyastream_demo")
display(spark.sql("SELECT current_catalog(), current_user()"))
