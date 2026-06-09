"""Scripted LLM backend for tests: plays back a fixed sequence of turns and
records every request it receives."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, AsyncIterator

from jarvis.llm.models import CompletionChunk, Message, ToolCall, Usage


@dataclass
class FakeTurn:
    text: str = ""
    tool_calls: list[ToolCall] | None = None
    malformed: bool = False


@dataclass
class RecordedRequest:
    model: str | None
    messages: list[Message]
    tools: list[dict[str, Any]] | None


@dataclass
class FakeLLM:
    turns: list[FakeTurn]
    name: str = "fake"
    requests: list[RecordedRequest] = field(default_factory=list)

    async def stream(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        model: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 2048,
    ) -> AsyncIterator[CompletionChunk]:
        self.requests.append(RecordedRequest(model=model, messages=list(messages), tools=tools))
        if not self.turns:
            raise AssertionError("FakeLLM ran out of scripted turns")
        turn = self.turns.pop(0)
        for word in turn.text.split(" "):
            if word:
                yield CompletionChunk(text=word + " ")
        yield CompletionChunk(
            done=True,
            tool_calls=turn.tool_calls,
            usage=Usage(prompt_tokens=10, completion_tokens=5),
            malformed_tool_call=turn.malformed,
        )


def tool_call(name: str, call_id: str = "call_1", **arguments: Any) -> ToolCall:
    return ToolCall(id=call_id, name=name, arguments=arguments)
