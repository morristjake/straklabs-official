"""Backend-neutral message/tool-call dataclasses shared across the agent."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Literal

Role = Literal["system", "user", "assistant", "tool"]


@dataclass(slots=True)
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]

    @classmethod
    def from_raw(cls, call_id: str, name: str, raw_arguments: str) -> "ToolCall":
        """Parse a tool call as streamed from the API. Raises ValueError on bad JSON."""
        try:
            args = json.loads(raw_arguments or "{}")
        except json.JSONDecodeError as e:
            raise ValueError(f"malformed tool arguments for {name}: {e}") from e
        if not isinstance(args, dict):
            raise ValueError(f"tool arguments for {name} must be an object")
        return cls(id=call_id, name=name, arguments=args)


@dataclass(slots=True)
class Message:
    role: Role
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    tool_call_id: str | None = None  # set on role="tool" results
    name: str | None = None
    images_b64: list[str] = field(default_factory=list)  # png screenshots for vision turns

    def to_openai(self) -> dict[str, Any]:
        msg: dict[str, Any] = {"role": self.role}
        if self.images_b64 and self.role == "user":
            content: list[dict[str, Any]] = [{"type": "text", "text": self.content}]
            for img in self.images_b64:
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{img}"},
                })
            msg["content"] = content
        else:
            msg["content"] = self.content
        if self.tool_calls:
            msg["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.name, "arguments": json.dumps(tc.arguments)},
                }
                for tc in self.tool_calls
            ]
        if self.tool_call_id:
            msg["tool_call_id"] = self.tool_call_id
        if self.name:
            msg["name"] = self.name
        return msg


@dataclass(slots=True)
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def add(self, other: "Usage") -> None:
        self.prompt_tokens += other.prompt_tokens
        self.completion_tokens += other.completion_tokens


@dataclass(slots=True)
class CompletionChunk:
    """One streamed delta: either text, completed tool calls, or end-of-stream."""

    text: str = ""
    tool_calls: list[ToolCall] | None = None
    done: bool = False
    usage: Usage | None = None
    malformed_tool_call: bool = False
