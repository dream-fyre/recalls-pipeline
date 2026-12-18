"""Phase 2 — Load validated records into DuckDB (later Snowflake), incrementally and idempotently.

Leave this alone until Phase 1 works end to end. Questions to answer when you get here:
  - Where do you store the high-water mark (the last report_date you loaded)?
  - Running the job twice in a row must not create duplicates. MERGE / INSERT ... ON CONFLICT?
  - If the run fails halfway, what state is the table in? Does a re-run fix it?
  - Should you keep the raw JSON alongside the cleaned columns? (Hint: it makes reprocessing easy.)
"""


def get_high_water_mark(db_path: str) -> str | None:
    # TODO (Phase 2)
    raise NotImplementedError


def upsert_recalls(db_path: str, recalls: list) -> int:
    """Return the number of rows inserted or updated."""
    # TODO (Phase 2)
    raise NotImplementedError
