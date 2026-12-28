# Databricks notebook source
display(spark.sql("SELECT hospital,sum(records) events,sum(total)/sum(records) weighted_mean FROM arogyastream_demo.gold GROUP BY hospital ORDER BY events DESC"))
