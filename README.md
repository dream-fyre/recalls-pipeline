# Medical Device Recalls Pipeline

A Python data pipeline that pulls FDA medical device recall data, validates it,
and loads it incrementally, so a hospital supply chain team can quickly see which
recalls affect products they stock.

## Why this project
I work in healthcare supply chain integration, connecting hospital ERP systems with
suppliers through EDI. When a device is recalled, hospitals need to find out fast
whether affected lots are on their shelves. This project builds the data side of that:
a reliable, scheduled pipeline over the openFDA recall data, designed with the same
concerns I deal with in production integrations: retries, reprocessing without
duplicates, and handling bad records without stopping the run.

## Architecture

    openFDA API ──► extract.py ──► models.py ──► load.py ──► DuckDB / Snowflake
                    (paginate,     (validate,    (incremental,
                     retry)         clean)        idempotent)
                                       │
                                       └──► rejected records logged
                                            (rejects table in Phase 2)

    Scheduler (GitHub Actions / AWS Lambda) runs the pipeline daily.

**Status:** extract and validate are complete (Phase 1). Loading, scheduling and
alerting are in progress.

## Data source
- openFDA Device Recall Enforcement Reports: `https://api.fda.gov/device/enforcement.json`
- About 40,800 records, updated weekly
- Results are paginated with a cursor (`Link` header, `rel="next"`); offset paging
  (`skip`) can't reach records past roughly 26,000
- Returns 404 when a search matches nothing; the pipeline treats that as zero
  records, not an error
- Dates come back as `YYYYMMDD` strings; date searches use `YYYY-MM-DD`

## Getting started
Requires Python 3.10+ (developed on 3.12).

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env               # then add your free openFDA API key
python -m recalls_pipeline.main
pytest
```

**Configuration:** settings are read from `.env`. Environment variables already set
in your shell take priority over `.env` (intentional, so deployed environments can
override it). If a change to `.env` doesn't seem to apply, open a new terminal or
`unset` the variable.

## Sample output
    INFO     | recalls_pipeline | Pipeline run started
    INFO     | recalls_pipeline | Page size: 1000
    INFO     | recalls_pipeline.extract | Page 1: 1000 records
    ...
    INFO     | recalls_pipeline.extract | Page 41: 821 records
    INFO     | recalls_pipeline.extract | Fetched 40821 records across 41 pages
    WARNING  | recalls_pipeline | Rejected record recall_number='' event_id='94520': ('recall_number',): Input should be a valid string
    INFO     | recalls_pipeline | Fetched 40821, valid 40820, rejected 1
    INFO     | recalls_pipeline | Pipeline run finished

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
- [x] Phase 1 – Extractor with pagination, retries, logging, validation
- [ ] Phase 2 – Incremental, idempotent loads into DuckDB
- [ ] Phase 3 – Tests + GitHub Actions CI
- [ ] Phase 4 – Snowflake + scheduled cloud runs + failure alerts
- [ ] Phase 5 (stretch) – dbt models / Airflow
