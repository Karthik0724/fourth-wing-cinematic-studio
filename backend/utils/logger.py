# backend/utils/logger.py
# Structured JSON logging via structlog.
# All log entries are JSONL format — one JSON object per line.
# Writes to: console (human-readable) AND logs/storyverse_TIMESTAMP.jsonl

import logging
import sys
import structlog
from pathlib import Path
from datetime import datetime


def configure_logging(log_dir: Path, level: str = "INFO"):
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"storyverse_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, level.upper(), logging.INFO),
    )

    structlog.configure(
        processors=[
            structlog.stdlib.add_log_level,
            # add_logger_name is stdlib-only; name is bound via get_logger() instead
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        logger_factory=structlog.PrintLoggerFactory(
            file=open(log_file, "a", buffering=1)  # line-buffered
        ),
    )


def get_logger(name: str):
    return structlog.get_logger().bind(logger=name)
