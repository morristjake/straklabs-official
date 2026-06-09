"""LLM backends. Ollama and OpenRouter both speak the OpenAI chat-completions
protocol, so a single implementation covers both — the only difference is the
base URL and API key."""

from __future__ import annotations

from typing import Any, AsyncIterator, Protocol

from openai import AsyncOpenAI

from jarvis.config import JarvisConfig, Secrets
from jarvis.llm.models import CompletionChunk, Message, ToolCall, Usage


class LLMBackend(Protocol):
    name: str

    def stream(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        model: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 2048,
    ) -> AsyncIterator[CompletionChunk]: ...


class OpenAICompatBackend:
    """Streams chat completions from any OpenAI-compatible endpoint."""

    def __init__(self, name: str, base_url: str, api_key: str, default_model: str) -> None:
        self.name = name
        self.default_model = default_model
        # Ollama ignores the key but the SDK requires one.
        self._client = AsyncOpenAI(base_url=base_url, api_key=api_key or "ollama")

    async def stream(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        model: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 2048,
    ) -> AsyncIterator[CompletionChunk]:
        kwargs: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": [m.to_openai() for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        if tools:
            kwargs["tools"] = tools

        # Accumulate tool-call fragments across deltas; they arrive piecewise.
        pending: dict[int, dict[str, str]] = {}
        usage = Usage()

        stream = await self._client.chat.completions.create(**kwargs)
        async for chunk in stream:
            if getattr(chunk, "usage", None):
                usage = Usage(
                    prompt_tokens=chunk.usage.prompt_tokens or 0,
                    completion_tokens=chunk.usage.completion_tokens or 0,
                )
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta.content:
                yield CompletionChunk(text=delta.content)
            for tc in delta.tool_calls or []:
                slot = pending.setdefault(tc.index, {"id": "", "name": "", "args": ""})
                if tc.id:
                    slot["id"] = tc.id
                if tc.function:
                    if tc.function.name:
                        slot["name"] += tc.function.name
                    if tc.function.arguments:
                        slot["args"] += tc.function.arguments

        calls: list[ToolCall] = []
        malformed = False
        for i in sorted(pending):
            slot = pending[i]
            try:
                calls.append(
                    ToolCall.from_raw(slot["id"] or f"call_{i}", slot["name"], slot["args"])
                )
            except ValueError:
                malformed = True
        yield CompletionChunk(
            done=True,
            tool_calls=calls or None,
            usage=usage,
            malformed_tool_call=malformed,
        )


def build_backends(cfg: JarvisConfig, secrets: Secrets) -> dict[str, LLMBackend]:
    """One backend per provider; tiers map onto these by name."""
    backends: dict[str, LLMBackend] = {
        "ollama": OpenAICompatBackend(
            name="ollama",
            base_url=cfg.models.ollama_base_url,
            api_key="ollama",
            default_model=cfg.models.tiers["local_fast"].model,
        )
    }
    if secrets.openrouter_api_key:
        backends["openrouter"] = OpenAICompatBackend(
            name="openrouter",
            base_url=cfg.models.openrouter_base_url,
            api_key=secrets.openrouter_api_key,
            default_model=cfg.models.tiers["cloud_smart"].model,
        )
    return backends
