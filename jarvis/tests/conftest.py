from __future__ import annotations

import asyncio

import pytest

from jarvis.config import JarvisConfig
from jarvis.events import EventBus


@pytest.fixture
def bus() -> EventBus:
    b = EventBus()
    try:
        b.bind_loop(asyncio.get_event_loop())
    except RuntimeError:
        pass
    return b


@pytest.fixture
def config(tmp_path) -> JarvisConfig:
    cfg = JarvisConfig()
    cfg.data_dir = str(tmp_path / "data")
    cfg.memory.db_path = str(tmp_path / "memory.db")
    cfg.safety.workspace_dir = str(tmp_path / "workspace")
    return cfg
