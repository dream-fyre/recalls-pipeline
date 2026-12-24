# Extract and validate; invalid records are logged and skipped

import logging
import sys

from pydantic import ValidationError

from recalls_pipeline.config import get_settings
from recalls_pipeline.extract import fetch_all
from recalls_pipeline.logging_setup import setup_logging
from recalls_pipeline.models import Recall

logger = logging.getLogger("recalls_pipeline")


def run() -> int:
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("Pipeline run started")
    logger.info("Page size: %s", settings.page_size)

    try:
        # Phase 1: call fetch_all(), validate each record with Recall, and count good vs. bad records
        valid = []
        rejected = 0
        fetched = 0

        for record in fetch_all(settings):
            fetched += 1
            try:
                valid.append(Recall.model_validate(record))
            except ValidationError as e:
                rejected += 1
                reason = "; ".join(f"{err['loc']}: {err['msg']}" for err in e.errors())
                logger.warning(
                    "Rejected record recall_number=%r event_id=%r: %s",
                    record.get("recall_number"),
                    record.get("event_id"),
                    reason,
                )

        logger.info("Fetched %s, valid %s, rejected %s", fetched, len(valid), rejected)

        # Future: load 'valid' into DuckDB here

    except Exception:
        logger.exception("Pipeline run failed")
        return 1

    logger.info("Pipeline run finished")
    return 0


if __name__ == "__main__":
    sys.exit(run())
