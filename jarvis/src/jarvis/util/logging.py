"""Loguru setup with an optional EventBus sink so the HUD mirrors the log."""

from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from jarvis.events import EventBus, LogLine


def setup_logging(data_dir: Path, bus: EventBus | None = None, level: str = "INFO") -> None:
    logger.remove()
    logger.add(sys.stderr, level=level, enqueue=False)
    data_dir.mkdir(parents=True, exist_ok=True)
    logger.add(data_dir / "jarvis.log", rotation="5 MB", retention=5, level="DEBUG")
    if bus is not None:
        def _bus_sink(message) -> None:
            record = message.record
            bus.publish(LogLine(level=record["level"].name, message=record["message"]))
        logger.add(_bus_sink, level=level)
