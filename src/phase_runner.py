"""Phase orchestration shared by the three local build commands."""

from __future__ import annotations

import csv
import logging
from collections.abc import Callable, Iterable
from pathlib import Path

Step = tuple[str, Callable[[], int | None]]


def run_steps(phase: int, steps: Iterable[Step], logger: logging.Logger) -> int:
    """Stop at the first failed gate. Only the command-line wrapper may exit."""
    for name, function in steps:
        logger.info("Phase %d | %s", phase, name)
        try:
            result = function()
        except RuntimeError as exc:
            logger.error("Phase %d failed at %s: %s", phase, name, exc)
            return 1
        if result not in (None, 0):
            logger.error("Phase %d failed at %s (rc=%s)", phase, name, result)
            return int(result)
    logger.info("PHASE %d COMPLETE", phase)
    return 0


def count_records(path: Path) -> int:
    """Count CSV rows rather than physical lines in quoted fields."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = csv.reader(handle, strict=True)
        next(rows, None)
        return sum(1 for row in rows if row)
