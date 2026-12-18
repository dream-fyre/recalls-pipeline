"""Logging to the console and to a file, with timestamps."""

import logging
from pathlib import Path


def setup_logging(level: str = "INFO", log_file: str = "data/pipeline.log") -> None:
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(log_file)],
    )
