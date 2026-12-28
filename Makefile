setup:
	bash scripts/setup.sh
batch:
	python generate.py
	python pipeline.py
test:
	python -m pytest -q
bench:
	python bench.py
stream:
	python stream.py clean --live
stop:
	docker compose --profile full down
clean:
	python -c "import shutil,pathlib; p=pathlib.Path('data/bench'); assert p.resolve().parent==pathlib.Path('data').resolve(); shutil.rmtree(p) if p.exists() else None"
