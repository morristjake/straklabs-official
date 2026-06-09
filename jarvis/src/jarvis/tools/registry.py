"""Tool registry: declare a tool once as a typed Python function, get an
OpenAI-format JSON schema for free. Both Ollama and OpenRouter accept the same
schema, which is what keeps the agent loop backend-blind."""

from __future__ import annotations

import asyncio
import inspect
import json
from dataclasses import dataclass
from typing import Annotated, Any, Awaitable, Callable, get_args, get_origin, get_type_hints

from pydantic import BaseModel, Field, ValidationError, create_model

from jarvis.llm.models import ToolCall

# Risk tiers (see safety/policy.py): T0 read-only, T1 reversible, T2 confirm, T3 blocked.
T0, T1, T2, T3 = 0, 1, 2, 3

RiskFn = Callable[[dict[str, Any]], int]


class ToolError(Exception):
    """Raised by tools for expected failures; message goes back to the model."""


@dataclass(slots=True)
class ToolSpec:
    name: str
    description: str
    params_model: type[BaseModel]
    handler: Callable[..., Any | Awaitable[Any]]
    risk: int | RiskFn = T0

    def risk_for(self, args: dict[str, Any]) -> int:
        return self.risk(args) if callable(self.risk) else self.risk

    def schema(self) -> dict[str, Any]:
        params = self.params_model.model_json_schema()
        params.pop("title", None)
        for prop in params.get("properties", {}).values():
            prop.pop("title", None)
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": params,
            },
        }


def _build_params_model(fn: Callable, name: str) -> type[BaseModel]:
    hints = get_type_hints(fn, include_extras=True)
    fields: dict[str, Any] = {}
    for pname, param in inspect.signature(fn).parameters.items():
        if pname == "self":
            continue
        ann = hints.get(pname, str)
        description = None
        if get_origin(ann) is Annotated:
            base, *meta = get_args(ann)
            for m in meta:
                if isinstance(m, str):
                    description = m
            ann = base
        default = ... if param.default is inspect.Parameter.empty else param.default
        fields[pname] = (ann, Field(default, description=description))
    return create_model(f"{name}_params", **fields)


def tool(
    name: str | None = None,
    description: str | None = None,
    risk: int | RiskFn = T0,
) -> Callable[[Callable], Callable]:
    """Mark a function (or method) as a tool. Register it with ToolRegistry.add()."""

    def deco(fn: Callable) -> Callable:
        fn.__tool_meta__ = {  # type: ignore[attr-defined]
            "name": name or fn.__name__,
            "description": description or inspect.getdoc(fn) or fn.__name__,
            "risk": risk,
        }
        return fn

    return deco


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}

    def add(self, fn: Callable) -> None:
        meta = getattr(fn, "__tool_meta__", None)
        if meta is None:
            raise ValueError(f"{fn} is not decorated with @tool")
        spec = ToolSpec(
            name=meta["name"],
            description=meta["description"],
            params_model=_build_params_model(fn, meta["name"]),
            handler=fn,
            risk=meta["risk"],
        )
        if spec.name in self._tools:
            raise ValueError(f"duplicate tool name: {spec.name}")
        self._tools[spec.name] = spec

    def add_all(self, toolset: object) -> None:
        """Register every @tool-decorated method on a toolset instance."""
        for _, member in inspect.getmembers(toolset, callable):
            if hasattr(member, "__tool_meta__"):
                self.add(member)

    def get(self, name: str) -> ToolSpec | None:
        return self._tools.get(name)

    def names(self) -> list[str]:
        return sorted(self._tools)

    def schemas(self, names: list[str] | None = None) -> list[dict[str, Any]]:
        specs = self._tools.values() if names is None else [
            self._tools[n] for n in names if n in self._tools
        ]
        return [s.schema() for s in specs]

    def risk_for(self, call: ToolCall) -> int:
        spec = self._tools.get(call.name)
        if spec is None:
            return T0
        return spec.risk_for(call.arguments)

    async def execute(self, call: ToolCall) -> str:
        """Validate args, run the tool, return a string result for the model."""
        spec = self._tools.get(call.name)
        if spec is None:
            return f"ERROR: unknown tool '{call.name}'. Available: {', '.join(self.names())}"
        try:
            validated = spec.params_model.model_validate(call.arguments)
        except ValidationError as e:
            return f"ERROR: invalid arguments for {call.name}: {e.errors(include_url=False)}"
        kwargs = validated.model_dump()
        try:
            result = spec.handler(**kwargs)
            if asyncio.iscoroutine(result):
                result = await result
        except ToolError as e:
            return f"ERROR: {e}"
        if result is None:
            return "ok"
        if isinstance(result, str):
            return result
        return json.dumps(result, ensure_ascii=False, default=str)
