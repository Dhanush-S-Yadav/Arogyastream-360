# api documentation

Run uvicorn backend.app:app and visit /docs for every endpoint. Aggregate queries accept hospital, department, day, offset and limit up to 500. Example /api/v1/admissions?hospital=hospital-0&day=2025-01-01. Readiness requires a published dataset or accessible mart. Set DATABASE_URL to read PostgreSQL and DRUID_URL to route ICU totals to Druid. Druid filtering supports only hospital. Occupancy is site-level. Unavailable files return 503.
