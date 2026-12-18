"""Entry point: python -m recalls_pipeline.main"""

import logging
import sys

from recalls_pipeline.config import get_settings
from recalls_pipeline.logging_setup import setup_logging

logger = logging.getLogger("recalls_pipeline")


def run() -> int:
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("Pipeline run started")

    try:
        # Phase 1: call fetch_all(), validate each record with Recall, and count good vs. bad records
        # Phase 2: read the high-water mark -> fetch only newer records -> upsert
        # TODO
        pass
    except Exception:
        logger.exception("Pipeline run failed")
        # Phase 4: send a failure alert here
        return 1

    logger.info("Pipeline run finished")
    return 0


if __name__ == "__main__":
    sys.exit(run())
