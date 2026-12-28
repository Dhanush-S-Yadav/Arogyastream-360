# delta lake

Each transaction commits a table version under _delta_log. Time travel depends on retaining both logs and underlying files. delta_lab.py uses a unique private table, changes one row, deletes it, restores it with an extra field, optimizes files and checks version zero. Never shorten retention for this exercise. Local Delta paths use the OSS extension. Databricks uses managed tables.
