# Databricks notebook source
# Set checkpoint to a writable Volume directory. Keep it for retries.
checkpoint=""
if not checkpoint:
    spark.sql("CREATE VOLUME IF NOT EXISTS arogyastream_demo.checkpoints")
    checkpoint="/Volumes/"+spark.sql("SELECT current_catalog()").first()[0]+"/arogyastream_demo/checkpoints/icu"
query=(spark.readStream.table("arogyastream_demo.silver").writeStream.option("checkpointLocation",checkpoint).trigger(availableNow=True).toTable("arogyastream_demo.stream_copy"))
query.awaitTermination()
display(spark.table("arogyastream_demo.stream_copy").limit(10))
