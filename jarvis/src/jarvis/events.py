"""Async event bus — the spine of Jarvis.

Every subsystem (voice, agent, HUD, safety) communicates exclusively through
typed events published on the :class:`EventBus`. Subscribers receive events on
their own queue, so a slow consumer (e.g. the HUD) can never stall the agent.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import AsyncIterator, TypeVar


@dataclass(frozen=True, slots=True)
class Event:
    """Base class for all bus events."""


# --------------------------------------------------------------------------- lifecycle
@dataclass(frozen=True, slots=True)
class StateChanged(Event):
    subsystem: str
    state: str


@dataclass(frozen=True, slots=True)
class ShutdownRequested(Event):
    reason: str = ""


# --------------------------------------------------------------------------- voice
@dataclass(frozen=True, slots=True)
class WakeDetected(Event):
    score: float = 1.0


@dataclass(frozen=True, slots=True)
class ListeningStarted(Event):
    pass


@dataclass(frozen=True, slots=True)
class TranscriptReady(Event):
    text: str


@dataclass(frozen=True, slots=True)
class SpeechStarted(Event):
    text: str = ""


@dataclass(frozen=True, slots=True)
class SpeechFinished(Event):
    interrupted: bool = False


# --------------------------------------------------------------------------- agent
@dataclass(frozen=True, slots=True)
class AgentStarted(Event):
    task: str


@dataclass(frozen=True, slots=True)
class AgentToken(Event):
    text: str


@dataclass(frozen=True, slots=True)
class AgentFinished(Event):
    response: str
    error: str | None = None


@dataclass(frozen=True, slots=True)
class ToolCallStarted(Event):
    tool: str
    args: dict
    risk_tier: int


@dataclass(frozen=True, slots=True)
class ToolCallFinished(Event):
    tool: str
    ok: bool
    result_preview: str


@dataclass(frozen=True, slots=True)
class ModelEscalated(Event):
    from_tier: str
    to_tier: str
    reason: str


# --------------------------------------------------------------------------- safety
@dataclass(frozen=True, slots=True)
class ConfirmationRequested(Event):
    request_id: str
    description: str
    options: tuple[str, ...] = ("allow", "deny")


@dataclass(frozen=True, slots=True)
class ConfirmationResolved(Event):
    request_id: str
    choice: str


@dataclass(frozen=True, slots=True)
class KillSwitchEngaged(Event):
    source: str = "hotkey"


# --------------------------------------------------------------------------- misc
@dataclass(frozen=True, slots=True)
class LogLine(Event):
    level: str
    message: str
    ts: float = field(default_factory=time.time)


E = TypeVar("E", bound=Event)


class Subscription:
    """A per-subscriber queue of events, usable as an async iterator."""

    def __init__(self, bus: "EventBus", types: tuple[type[Event], ...], maxsize: int) -> None:
        self._bus = bus
        self._types = types
        self._queue: asyncio.Queue[Event] = asyncio.Queue(maxsize)
        self._closed = False

    def matches(self, event: Event) -> bool:
        return not self._types or isinstance(event, self._types)

    def deliver(self, event: Event) -> None:
        if self._closed:
            return
        try:
            self._queue.put_nowait(event)
        except asyncio.QueueFull:
            # Drop the oldest event rather than block the publisher.
            try:
                self._queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
            self._queue.put_nowait(event)

    async def get(self) -> Event:
        return await self._queue.get()

    def close(self) -> None:
        self._closed = True
        self._bus._remove(self)

    def __aiter__(self) -> AsyncIterator[Event]:
        return self

    async def __anext__(self) -> Event:
        if self._closed:
            raise StopAsyncIteration
        return await self._queue.get()


class EventBus:
    """In-process pub/sub. Publish is synchronous and never blocks."""

    def __init__(self) -> None:
        self._subs: list[Subscription] = []
        self._loop: asyncio.AbstractEventLoop | None = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        """Record the loop so threads can publish safely."""
        self._loop = loop

    def subscribe(self, *types: type[Event], maxsize: int = 256) -> Subscription:
        sub = Subscription(self, types, maxsize)
        self._subs.append(sub)
        return sub

    def _remove(self, sub: Subscription) -> None:
        if sub in self._subs:
            self._subs.remove(sub)

    def publish(self, event: Event) -> None:
        for sub in list(self._subs):
            if sub.matches(event):
                sub.deliver(event)

    def publish_threadsafe(self, event: Event) -> None:
        """Publish from a non-loop thread (audio callbacks, hotkey listener)."""
        if self._loop is None:
            raise RuntimeError("EventBus.bind_loop() must be called before threadsafe publish")
        self._loop.call_soon_threadsafe(self.publish, event)

    async def wait_for(self, event_type: type[E], timeout: float | None = None) -> E:
        """Convenience: wait for the next event of a given type."""
        sub = self.subscribe(event_type)
        try:
            event = await asyncio.wait_for(sub.get(), timeout)
            return event  # type: ignore[return-value]
        finally:
            sub.close()
