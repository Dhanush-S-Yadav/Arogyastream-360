# data dictionary

id is a globally prefixed natural key. kind names the entity. hospital, doctor, patient, admission, bed, device, department and medication are optional references depending on kind. ts and updated are ISO timestamps interpreted as UTC. version is the schema version. label is synthetic display text. value is INR for billing, elapsed minutes for lab, unit count for pharmacy, bed count for capacity and simulated observations for ICU. Other rows use a unit weight. See reports/manifest.json for counts and anomalies.
