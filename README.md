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

- **Retries:**
  - *Retried* (temporary problems): 429 rate limits, 500–504 server errors,
    timeouts, and connection errors.
  - *Not retried:* 400 and other 4xx errors mean the request itself is wrong,
    so the run fails right away. 404 isn't treated as an error, since openFDA
    returns it when a search has no matches; the run just ends with zero records.
  - *Backoff:* exponential, starting at 1s and capped at 30s, so short blips
    resolve quickly without hammering a struggling server.
  - *Limit:* 4 attempts in total, then the run fails and logs the error.
  - *Longer outages:* handled by the schedule, not by retries. The next run
    resumes from the last loaded date (Phase 2).
- **Pagination:** how you walk the full result set
    follow the Link header (cursor-based) because skip caps out around 26K records and gets slower the deeper it goes; stop when there's no Link header.
- **Incremental loads:** how the high-water mark works
- **Idempotency:** why re-running the job doesn't create duplicates
- **Failure handling & alerting:** what happens when something breaks
    404 handling: means no matches, so treat it as zero records, not an error.
- Dates: query with YYYY-MM-DD, parse responses from YYYYMMDD.
- **Validation:** each record is checked against a `Recall` model (pydantic)
  before loading.
  - *Required:* `recall_number` (unique ID), `event_id`, `status`,
    `classification`, `recalling_firm`, `recall_initiation_date`, `report_date`.
    A field is required only if the record is unusable without it, not just
    because it's usually filled in.
  - *Optional:* `product_description`, `reason_for_recall`, `code_info`,
    `voluntary_mandated`, `distribution_pattern`.
  - *Product identifier rule:* a record must have `product_description` or
    `code_info`. A recall that doesn't say what product it covers isn't useful.
  - *Cleaning:* empty strings are treated as missing; dates are parsed from
    openFDA's `YYYYMMDD` format.
  - *Rules based on data profiling:* a full load of 40,821 records was checked
    for missing values before these rules were set. Example: one Medline
    recall had no `product_description` but listed every affected lot in
    `code_info`, so `product_description` was made optional.
  - *Reject, don't discard:* invalid records are logged with the reason and
    the run continues. Currently 1 record is rejected: a recall FDA hasn't
    classified yet, so it has no `recall_number`. It will load normally once
    FDA assigns one.

## Roadmap
- [ ] Phase 1 – Extractor with pagination, retries, logging, validation
- [ ] Phase 2 – Incremental, idempotent loads into DuckDB
- [ ] Phase 3 – Tests + GitHub Actions CI
- [ ] Phase 4 – Snowflake + scheduled cloud runs + failure alerts
- [ ] Phase 5 (stretch) – dbt models / Airflow
