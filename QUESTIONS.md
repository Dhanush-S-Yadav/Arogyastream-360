# Interview practice

## Python

1. **Why use generators for large exports?** They yield one record at a time to bound memory.

2. **Why seed Faker separately?** Its random state differs from Python's local Random instance.

3. **Why use pathlib?** It composes paths without hardcoded separators.

4. **Why open a file with with?** It closes the handle on normal exit and exceptions.

5. **Why use monotonic time?** Wall-clock adjustments can distort elapsed measurements.

## SQL

6. **What is a primary key?** A unique non-null identity such as facts.id.

7. **What is a foreign key?** A database constraint requiring a referenced row to exist.

8. **How do you count distinct patients?** Count distinct patient keys after aligning historical versions.

9. **Why can a left join increase row counts?** Multiple matches on the right multiply each left row.

10. **Why group before joining facts?** It avoids multiplying many readings by many bills.

## Spark

11. **What is a transformation?** A lazy plan operation such as filter or select.

12. **What is an action?** A request such as count that executes the plan.

13. **What does a driver do?** It constructs the plan and coordinates tasks.

14. **What does an executor do?** It runs partition tasks and stores cached blocks.

15. **What is a stage boundary?** A shuffle typically separates groups of pipelined tasks.

## PySpark

16. **Why use from_json?** An explicit schema turns payload strings into typed columns.

17. **Why explode_outer?** It expands arrays while preserving empty or null entries for inspection.

18. **Why prefer native expressions?** Spark can optimize them without Python row serialization.

19. **Why cast timestamps?** Lexical order can misrepresent time across formats.

20. **When is collect risky?** Large results can exhaust driver memory.

## Optimization

21. **What is broadcast?** Replicating a small relation to workers to avoid a large join shuffle.

22. **What is skew?** Hot keys give a few tasks far more work.

23. **How would you diagnose skew?** Compare task durations and shuffle input distributions.

24. **What does AQE use?** Runtime statistics to revise parts of a physical plan.

25. **How do you verify a join strategy?** Inspect the physical plan and executed SQL metrics.

## Storage

26. **Why Parquet?** Column pruning and compression can reduce scan bytes.

27. **Why keep CSV?** Many upstream systems export it directly.

28. **How large was the single Parquet output?** The small test wrote 12,699 bytes of part files.

29. **Why compact?** Small files create listing and scheduling overhead.

30. **Why avoid patient partitions?** Very high cardinality creates many tiny directories.

## Delta Lake

31. **What does the transaction log track?** Committed file additions, removals and metadata.

32. **What is MERGE?** A match-based operation that updates existing rows or inserts missing ones.

33. **Why reduce source revisions before MERGE?** Multiple updates to one target can be ambiguous.

34. **What is time travel?** Reading a previous committed table snapshot.

35. **Why can time travel fail?** Required logs or old files may have expired.

## Delta operations

36. **How was evolution demonstrated?** A restored ICU row introduced origin with mergeSchema.

37. **Why reopen the Delta handle?** The earlier handle retained its old column schema.

38. **What does OPTIMIZE change?** It rewrites files while preserving logical rows.

39. **Why avoid aggressive VACUUM?** Active readers and older snapshots can still need files.

40. **Is Gold and Silver publication atomic together?** Each table commits separately.

## Databricks

41. **Which compute does Free Edition provide?** Quota-limited serverless compute.

42. **Why use managed tables?** They avoid requiring an external object store connection.

43. **How can a user supply a file?** Upload it to a writable Volume and use its path.

44. **Why use AvailableNow?** It finishes after available input is processed.

45. **Were the notebooks executed remotely?** No authenticated workspace execution was recorded.

## Ingestion

46. **How is replay recognized?** A content digest already in Bronze excludes the file.

47. **What happens when the file is renamed?** Identical bytes retain the digest.

48. **What happens when one row changes?** The file hash changes and row validation handles repeats.

49. **What is a high-water mark?** A stored boundary for changes already processed.

50. **Why can timestamp cursors miss rows?** Ties and late commits require overlap or a composite cursor.

## Batch

51. **Why maintain a manifest?** It supplies expected counts independently of business queries.

52. **What is a full load?** Ingesting the complete population for a baseline.

53. **What is incremental here?** Source file selection and newer-revision upserts.

54. **What is still recomputed?** Historical validation and Gold snapshots.

55. **How do you backfill?** Restore a dated export and rerun through the same gates.

## ETL and ELT

56. **Where is ELT visible?** Raw payloads are stored before Silver transformations.

57. **Where is ETL visible?** The PostgreSQL mart receives transformed aggregates.

58. **Why preserve Bronze?** It enables reprocessing after fixing rules.

59. **What is schema drift?** Incoming data departs from the agreed shape.

60. **What is a data contract?** A versioned agreement on meaning, types, keys and expectations.

## Modeling

61. **What is grain?** The exact business observation represented by one row.

62. **What is a dimension?** Descriptive context used to group facts.

63. **What is a conformed dimension?** One shared interpretation across fact tables.

64. **What is a natural key?** A source identity such as hospital-0.

65. **What is a surrogate key?** A warehouse-assigned identity independent of the source.

## History

66. **What is Type 1?** Replace current attributes without keeping prior values in that table.

67. **What is Type 2?** Retain revisions with effective intervals.

68. **Why LEAD?** It provides the next revision time as an exclusive end.

69. **How do you recognize a current row?** Its valid_to is null.

70. **How should a late fact resolve a patient?** Match its event time against the applicable interval.

## PostgreSQL

71. **Why use COPY?** It streams many rows with less statement overhead.

72. **Why wrap a refresh in a transaction?** A failure rolls the refresh back together.

73. **What does an index cost?** Extra storage and write maintenance.

74. **Why might an index be ignored?** A sequential scan can cost less for broad selections.

75. **What should improve in the mart?** Preserve surrogate keys across refreshes and resolve historical versions.

## Kafka

76. **What is a topic?** A named partitioned stream of retained records.

77. **What does the key control?** Default keyed partition selection.

78. **Where is ordering guaranteed?** Within a partition by offset.

79. **What is a consumer group?** Consumers sharing partitions for a subscription.

80. **Why is one broker fragile?** It lacks redundant replicas on other machines.

## Kafka recovery

81. **What is an offset?** A position within one topic partition.

82. **Why use acknowledgements?** They tell a producer whether the broker accepted a write.

83. **Can producer retries duplicate events?** Yes, preserve event identity and deduplicate downstream.

84. **What is a dead letter topic?** A separate stream for rejected messages.

85. **How should replay work?** Reuse original IDs and retain an explicit replay range.

## Streaming

86. **What is event time?** When the source says the event happened.

87. **What is arrival time?** When a record reached the broker under the configured timestamp policy.

88. **What is processing time?** When the computation handles the record.

89. **Why use watermarks?** They bound retained state based on observed event time.

90. **Why did the initial restart check fail?** Future fixture timestamps advanced the watermark too far.

## Windows

91. **What is a tumbling window?** A sequence of non-overlapping intervals.

92. **What is a sliding window?** An interval that advances by a smaller step than its length.

93. **Can sliding counts be summed directly?** Overlapping windows count the same observation multiple times.

94. **Why might append output be empty?** A window is waiting for the watermark to pass its end.

95. **What limits batch size?** maxOffsetsPerTrigger limits Kafka input per microbatch.

## Delivery

96. **What does a checkpoint store?** Query progress, offsets and state needed for restart.

97. **Why use distinct checkpoint directories?** Different query plans have independent state and offsets.

98. **What happens if a checkpoint disappears?** The query may replay retained data as a new stream.

99. **Is the Kafka sink exactly once?** Retries may repeat published messages.

100. **What did the restart test prove?** A replay preserved 12 clean rows and two new events raised it to 14.

## Airflow

101. **What is a DAG?** A directed acyclic graph of task dependencies.

102. **Why use a sensor?** To wait for a prerequisite such as a manifest.

103. **Why set retries?** Temporary failures may resolve after a delay.

104. **Why set an execution timeout?** To bound a hung task.

105. **Why keep continuous streaming separate?** It has an independent lifecycle and would occupy a worker indefinitely.

## Orchestration

106. **What is a logical date?** A scheduling reference for a run's data interval.

107. **Why disable automatic catchup locally?** It prevents a backlog from overwhelming the laptop.

108. **What does a task group do?** Organizes related tasks in the DAG graph.

109. **What does a failure callback record?** The failed task identity and run ID.

110. **Why is one active run insufficient across DAGs?** Independent DAGs can still write concurrently.

## Druid

111. **Why use Druid?** Time-oriented segments support analytical filters and aggregations.

112. **What is a segment?** A unit of indexed analytical data covering a time interval.

113. **What does rollup do?** Combines rows sharing a time bucket and dimensions.

114. **Why disable rollup here?** The reconciliation compares individual event counts.

115. **How is Delta exported?** Spark selects a small curated projection and submits JSON to the indexing service.

## Quality

116. **What was the reject count?** Fourteen rows in the dirty small batch.

117. **How is score calculated?** Valid rows divided by processed rows.

118. **Why classify the first error only?** It keeps failure bucket totals additive.

119. **How do you catch broken references?** Join to the appropriate key set and reject missing matches.

120. **How do you detect missing readings?** Add device sequence numbers and compare consecutive values.

## Privacy

121. **What counts as sensitive in this demo?** Names, patient IDs and linkable event histories.

122. **Why deterministic tokens?** Equal inputs must join across datasets.

123. **Why protect the salt?** Disclosure makes guessing predictable identifiers easier.

124. **Why restrict quarantine?** It can contain unmasked source payloads.

125. **Is the portfolio certified compliant?** No formal assessment was performed.

## Healthcare

126. **How is occupied capacity calculated?** Cumulative admissions minus discharges per hospital.

127. **Why group simultaneous moves?** It avoids transient counts based on arbitrary tie ordering.

128. **What is lab turnaround here?** Simulated minutes between admission and result.

129. **How do you aggregate average turnaround correctly?** Divide combined elapsed minutes by combined result counts.

130. **Why avoid clinical alarms?** These synthetic inputs have no clinical validation.

## Observability

131. **What is freshness?** Elapsed time since the relevant event or successful refresh.

132. **What is throughput?** Completed records divided by elapsed seconds.

133. **What is lag?** The distance between available and consumed offsets per partition.

134. **How do you investigate a failed gate?** Inspect audit rules then locate the rejected payloads.

135. **Why measure failure rate over a window?** Lifetime averages can hide a recent outage.

## APIs

136. **Why paginate?** Bound response size and client rendering work.

137. **Why bind query parameters?** Treat filter values as data in SQL.

138. **How does readiness differ from liveness?** Readiness checks dependencies while liveness indicates the process responds.

139. **Why use a connection pool?** Reuse bounded connections across requests.

140. **What happens without PostgreSQL?** Local Gold exports serve the aggregate API.

## Benchmarks

141. **Why warm up?** The first operation may include startup overhead.

142. **Why report a median?** It reduces the influence of an unusually slow run.

143. **Did broadcast always win?** It was slower in this small test.

144. **How do you check comparable scans?** Match row counts and measure checksums.

145. **Can this predict production latency?** The dataset and infrastructure are too small.

## System design

146. **How would you scale ingestion?** Partition by balanced keys and scale consumers to useful partition counts.

147. **How would you protect disaster recovery?** Back up data, logs and secrets separately and rehearse restores.

148. **How would you evolve schemas safely?** Test compatibility and introduce explicitly versioned readers.

149. **What if a hospital goes offline?** Track missing-site freshness and replay its retained files later.

150. **What is the next priority?** Test larger workloads, stable dimension keys and cross-service recovery before claiming readiness.
