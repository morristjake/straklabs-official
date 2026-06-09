from __future__ import annotations

import asyncio

import pytest

from jarvis.events import (
    AgentToken,
    EventBus,
    TranscriptReady,
    WakeDetected,
)


async def test_subscribe_receives_matching_types(bus: EventBus):
    sub = bus.subscribe(WakeDetected)
    bus.publish(AgentToken(text="ignored"))
    bus.publish(WakeDetected(score=0.9))
    event = await asyncio.wait_for(sub.get(), 1)
    assert isinstance(event, WakeDetected)
    assert event.score == 0.9
    assert sub._queue.empty()


async def test_subscribe_all_types(bus: EventBus):
    sub = bus.subscribe()
    bus.publish(WakeDetected())
    bus.publish(TranscriptReady(text="hi"))
    first = await sub.get()
    second = await sub.get()
    assert isinstance(first, WakeDetected)
    assert isinstance(second, TranscriptReady)


async def test_overflow_drops_oldest(bus: EventBus):
    sub = bus.subscribe(AgentToken, maxsize=2)
    for i in range(5):
        bus.publish(AgentToken(text=str(i)))
    got = [await sub.get() for _ in range(2)]
    assert [e.text for e in got] == ["3", "4"]


async def test_wait_for_timeout(bus: EventBus):
    with pytest.raises(asyncio.TimeoutError):
        await bus.wait_for(WakeDetected, timeout=0.05)


async def test_closed_subscription_not_delivered(bus: EventBus):
    sub = bus.subscribe(WakeDetected)
    sub.close()
    bus.publish(WakeDetected())
    assert sub._queue.empty()


async def test_publish_threadsafe(bus: EventBus):
    loop = asyncio.get_running_loop()
    bus.bind_loop(loop)
    sub = bus.subscribe(WakeDetected)
    await asyncio.to_thread(bus.publish_threadsafe, WakeDetected(score=0.7))
    event = await asyncio.wait_for(sub.get(), 1)
    assert event.score == 0.7
