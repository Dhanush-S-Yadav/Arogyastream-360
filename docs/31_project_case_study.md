# project case study

The first dirty batch contained 3,288 rows. Publishing all rows would include 14 invalid or repeated observations. After validation 3,274 remained. Updating one patient created an extra historical version without changing the published entity count. A future-dated streaming fixture initially pushed the watermark beyond legitimate new records. Moving the fixture into historical time and asserting the restart count exposed and resolved the test flaw.
