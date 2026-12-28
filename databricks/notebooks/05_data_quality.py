# Databricks notebook source
r=spark.sql("SELECT count(*) n,count(distinct id) ids,count(hospital) sites FROM arogyastream_demo.silver").first()
assert r.n==r.ids==r.sites and r.n>0
print(r)
