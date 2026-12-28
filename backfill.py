import sys, shutil
from datetime import date
from pipeline import run, root, session

day = date.fromisoformat(sys.argv[1]).isoformat()
file = root / "archive" / (day + ".ndjson")
shutil.copyfile(file, root / "raw" / file.name)
run(session())
