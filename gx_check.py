import os

os.environ["GX_ANALYTICS_ENABLED"] = "false"
import great_expectations as gx
import pandas as pd
from pathlib import Path

context = gx.get_context(mode="ephemeral")
asset = context.data_sources.add_pandas(name="gold").add_dataframe_asset(name="summary")
batch = asset.add_batch_definition_whole_dataframe("all").get_batch(
    batch_parameters={"dataframe": pd.read_json(Path("data/gold.ndjson"), lines=True)}
)
for rule in [
    gx.expectations.ExpectColumnValuesToNotBeNull(column="hospital"),
    gx.expectations.ExpectColumnValuesToBeBetween(column="records", min_value=1),
    gx.expectations.ExpectCompoundColumnsToBeUnique(
        column_list=["kind", "hospital", "department", "day"]
    ),
]:
    result = batch.validate(rule)
    if not result.success:
        raise ValueError(str(result))
    print("PASS", type(rule).__name__)
