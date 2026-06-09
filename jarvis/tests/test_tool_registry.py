from __future__ import annotations

import json
from typing import Annotated

import pytest

from jarvis.llm.models import ToolCall
from jarvis.tools.registry import T0, T2, ToolError, ToolRegistry, tool


@tool(description="Add two numbers.")
def add(a: Annotated[int, "first number"], b: int = 10) -> int:
    return a + b


@tool(name="fail", description="Always fails.", risk=T0)
def failing() -> str:
    raise ToolError("expected boom")


@tool(description="Risky depends on path.", risk=lambda args: T2 if "outside" in args["path"] else T0)
def write_thing(path: str) -> str:
    return f"wrote {path}"


@tool(description="Async tool.")
async def async_echo(text: str) -> dict:
    return {"echo": text}


@pytest.fixture
def registry() -> ToolRegistry:
    r = ToolRegistry()
    for fn in (add, failing, write_thing, async_echo):
        r.add(fn)
    return r


def test_schema_generation(registry: ToolRegistry):
    schema = next(s for s in registry.schemas() if s["function"]["name"] == "add")
    fn = schema["function"]
    assert fn["description"] == "Add two numbers."
    props = fn["parameters"]["properties"]
    assert props["a"]["type"] == "integer"
    assert props["a"]["description"] == "first number"
    assert props["b"]["default"] == 10
    assert fn["parameters"]["required"] == ["a"]


async def test_execute_sync_and_async(registry: ToolRegistry):
    out = await registry.execute(ToolCall(id="1", name="add", arguments={"a": 5}))
    assert out == "15"
    out = await registry.execute(ToolCall(id="2", name="async_echo", arguments={"text": "hi"}))
    assert json.loads(out) == {"echo": "hi"}


async def test_invalid_args_returns_error_string(registry: ToolRegistry):
    out = await registry.execute(ToolCall(id="1", name="add", arguments={"a": "not_an_int_x"}))
    assert out.startswith("ERROR: invalid arguments")


async def test_unknown_tool(registry: ToolRegistry):
    out = await registry.execute(ToolCall(id="1", name="nope", arguments={}))
    assert "unknown tool" in out


async def test_tool_error_is_caught(registry: ToolRegistry):
    out = await registry.execute(ToolCall(id="1", name="fail", arguments={}))
    assert out == "ERROR: expected boom"


def test_dynamic_risk(registry: ToolRegistry):
    low = ToolCall(id="1", name="write_thing", arguments={"path": "inside/x"})
    high = ToolCall(id="2", name="write_thing", arguments={"path": "outside/x"})
    assert registry.risk_for(low) == T0
    assert registry.risk_for(high) == T2


def test_toolset_class_registration():
    class MyTools:
        def __init__(self, prefix: str) -> None:
            self.prefix = prefix

        @tool(description="Greet.")
        def greet(self, name: str) -> str:
            return f"{self.prefix} {name}"

    r = ToolRegistry()
    r.add_all(MyTools("hello"))
    assert r.names() == ["greet"]


def test_duplicate_name_rejected(registry: ToolRegistry):
    with pytest.raises(ValueError, match="duplicate"):
        registry.add(add)


def test_malformed_raw_arguments():
    with pytest.raises(ValueError, match="malformed"):
        ToolCall.from_raw("id", "add", "{not json")
