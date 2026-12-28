from airflow.models import DagBag

bag = DagBag("airflow/dags", include_examples=False, safe_mode=False)
assert not bag.import_errors, bag.import_errors
assert len(bag.dags) == 10, bag.dags
for dag in bag.dags.values():
    dag.validate()
print("PASS", sorted(bag.dags))
