from __future__ import annotations

from jarvis.events import EventBus, ModelEscalated
from jarvis.llm.router import ModelRouter, TaskSignals


def make_router(config, bus, cloud=True) -> ModelRouter:
    return ModelRouter(config, bus, cloud_available=cloud)


def test_default_is_local(config, bus):
    r = make_router(config, bus)
    route = r.pick(TaskSignals(text="what time is it"))
    assert route.tier == "local_fast"
    assert route.backend == "ollama"


def test_vision_goes_to_cloud(config, bus):
    r = make_router(config, bus)
    route = r.pick(TaskSignals(text="what's on my screen", needs_vision=True))
    assert route.tier == "cloud_vision"


def test_vision_with_privacy_stays_local(config, bus):
    r = make_router(config, bus)
    s = TaskSignals(text="look at this", needs_vision=True, user_override="local")
    assert r.pick(s).tier == "local_vision"


def test_secret_in_text_pins_local(config, bus):
    r = make_router(config, bus)
    s = TaskSignals(text="my key is sk-or-abcdefghijklmnop1234 please use it", plan_steps=10)
    assert r.pick(s).tier == "local_fast"


def test_protected_path_pins_local(config, bus):
    r = make_router(config, bus)
    s = TaskSignals(text="read my ssh config", touched_paths=["C:\\Users\\jake\\.ssh\\config"])
    assert r.is_privacy_pinned(s)
    assert r.pick(s).tier == "local_fast"


def test_user_phrase_overrides_detected(config, bus):
    r = make_router(config, bus)
    s = TaskSignals(text="summarize this but keep it local")
    r.prepare(s)
    assert s.user_override == "local"
    s2 = TaskSignals(text="use claude for this one")
    r.prepare(s2)
    assert s2.user_override == "cloud"
    assert r.pick(s2).tier == "cloud_smart"


def test_big_plan_starts_on_cloud(config, bus):
    r = make_router(config, bus)
    assert r.pick(TaskSignals(text="do a thing", plan_steps=5)).tier == "cloud_smart"


def test_escalation_after_malformed_calls(config, bus):
    r = make_router(config, bus)
    sub = bus.subscribe(ModelEscalated)
    s = TaskSignals(text="rename my files")
    assert r.pick(s).tier == "local_fast"
    r.note_malformed_call(s)
    r.note_malformed_call(s)
    assert r.pick(s).tier == "cloud_smart"
    assert s.escalated
    event = sub._queue.get_nowait()
    assert "malformed" in event.reason


def test_success_resets_failure_counters(config, bus):
    r = make_router(config, bus)
    s = TaskSignals(text="task")
    r.note_failed_step(s)
    r.note_success(s)
    r.note_failed_step(s)
    assert r.pick(s).tier == "local_fast"


def test_no_cloud_available_falls_back_local(config, bus):
    r = make_router(config, bus, cloud=False)
    s = TaskSignals(text="task", plan_steps=9, needs_vision=False)
    assert r.pick(s).tier == "local_fast"
    s2 = TaskSignals(text="task", needs_vision=True)
    assert r.pick(s2).tier == "local_vision"
