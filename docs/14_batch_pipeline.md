# batch pipeline

Run python generate.py then python pipeline.py. The bronze, silver and gold arguments run one stage. CSV expects a header. JSON expects one object per file. NDJSON expects one object per line. Run python generate.py --cdc once after the baseline. Silver rechecks all Bronze history, then merges newer revisions only. Gold is a rebuilt snapshot. The manifest is a closed population contract, so revise expected counts before adding new IDs.
