"""Phase 1 — Validate and clean each record with pydantic.

YOUR code. Look at tests/fixtures/sample_response.json (or a real API response) and decide:
  - Which fields you actually need. Don't model all of them.
  - Which fields are required vs. optional. (Older records are missing some fields.)
  - How to turn 'YYYYMMDD' strings into real dates.
  - Which field uniquely identifies a record. You'll need it for idempotent loads in Phase 2.
"""

from pydantic import BaseModel


class Recall(BaseModel):
    # TODO: add fields, e.g.
    # recall_number: str
    # report_date: date
    # ...
    pass
