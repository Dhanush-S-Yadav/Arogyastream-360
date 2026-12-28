# architecture decisions

A common event schema keeps the number of Delta commits low on a laptop. It sacrifices domain-specific constraints, so typed fact views and branch rules are necessary. Processing a finite Kafka backlog makes tests reproducible. Historical revalidation trades CPU for a simple replay model. The local API reads exported aggregates to avoid a permanent Spark driver.
