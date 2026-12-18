# Medical Device Recalls Pipeline

A scheduled pipeline that tracks FDA medical device recalls so a hospital supply chain team can flag affected products.

## Why this project
<!-- 2–3 sentences: the problem, who'd use it, and what it demonstrates. -->

## Architecture
<!-- Add a simple diagram once Phase 2 works. Plain text is fine to start:

openFDA API  -->  extract.py  -->  models.py (validate)  -->  load.py  -->  DuckDB (local) / Snowflake (cloud)
                                                                    ^
                                                     scheduler (Lambda / GitHub Actions)
-->

## Data source
- openFDA Device Recall Enforcement Reports: `https://api.fda.gov/device/enforcement.json`
- Updated weekly; date fields come back as `YYYYMMDD` strings.

## Getting started
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .              # makes the recalls_pipeline package importable
cp .env.example .env          # then add your API key
python -m recalls_pipeline.main
pytest
```

## Design decisions

- **Retries:** what you retry, what you don't, and why
- **Pagination:** how you walk the full result set
    follow the Link header (cursor-based) because skip caps out around 26K records and gets slower the deeper it goes; stop when there's no Link header.
- **Incremental loads:** how the high-water mark works
- **Idempotency:** why re-running the job doesn't create duplicates
- **Failure handling & alerting:** what happens when something breaks
    404 handling: means no matches, so treat it as zero records, not an error.
- Dates: query with YYYY-MM-DD, parse responses from YYYYMMDD.

## Roadmap
- [ ] Phase 1 – Extractor with pagination, retries, logging, validation
- [ ] Phase 2 – Incremental, idempotent loads into DuckDB
- [ ] Phase 3 – Tests + GitHub Actions CI
- [ ] Phase 4 – Snowflake + scheduled cloud runs + failure alerts
- [ ] Phase 5 (stretch) – dbt models / Airflow
