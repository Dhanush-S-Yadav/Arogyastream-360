# data quality

Reject malformed input, unknown types or versions, unexpected top-level keys, invalid timestamps, nonpositive measures, missing references, incorrect admission order and duplicates. Quarantine retains source data. A record can violate several rules but only the first is counted. checks.py tests freshness and reconciles Gold. gx_check.py validates the small exported aggregate independently. Missing device samples between otherwise valid readings require sequence numbers, which are deferred.
