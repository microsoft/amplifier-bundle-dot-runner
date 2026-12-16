"""Canonical tool IDs survive host hooks, parallel calls and error exits.

Coding-agent-loop nlspec §§2.5/2.9 keeps tool-call identity across execution
and exposes host events independently of completion order and truncation.
"""

from unittest.mock import AsyncMock

import pytest
from amplifier_core.models import ToolResult

from .test_tool_output_delta import _make_harness, _text_response, _tool_response


class TestToolInputCorrelation:
    """Expose both host-hook ID fields while keeping native events on call_id."""

    @pytest.mark.asyncio
    async def test_parallel_repeated_names_keep_input_and_result_identity(self):
        import asyncio

        orch, ctx, provs, tools, hooks = _make_harness(
            config={"supports_parallel_tool_calls": True},
            responses=[
                _tool_response(
                    ("call-first", "read_file", {"path": "first"}),
                    ("call-second", "read_file", {"path": "second"}),
                ),
                _text_response("done"),
            ],
        )
        second_done = asyncio.Event()

        async def execute(arguments):
            if arguments["path"] == "first":
                await second_done.wait()
                await asyncio.sleep(0)
            else:
                second_done.set()
            return ToolResult(success=True, output=arguments["path"])

        tools["read_file"].execute.side_effect = execute
        ctx.get_messages = AsyncMock(return_value=[])
        await orch.execute("go", ctx, provs, tools, hooks)
        inputs = [data for event, data in hooks._emitted if event == "tool:pre"]
        results = [data for event, data in hooks._emitted if event == "tool:post"]
        for data in inputs + results:
            assert data["tool_call_id"] == data["call_id"]
        assert {data["call_id"]: data["tool_input"] for data in inputs} == {
            "call-first": {"path": "first"},
            "call-second": {"path": "second"},
        }
        assert [data["call_id"] for data in results] == ["call-second", "call-first"]
        assert {data["call_id"]: data["result"] for data in results} == {
            "call-first": "first",
            "call-second": "second",
        }
        identity_events = [
            (event, data["call_id"])
            for event, data in hooks._emitted
            if event
            in ("tool:pre", "tool:post", "agent:tool_call_start", "agent:tool_call_end")
        ]
        # Both calls start before either finishes; completion order is reversed.
        assert identity_events == [
            ("tool:pre", "call-first"),
            ("agent:tool_call_start", "call-first"),
            ("tool:pre", "call-second"),
            ("agent:tool_call_start", "call-second"),
            ("tool:post", "call-second"),
            ("agent:tool_call_end", "call-second"),
            ("tool:post", "call-first"),
            ("agent:tool_call_end", "call-first"),
        ]
        for event, data in hooks._emitted:
            if event in ("agent:tool_call_start", "agent:tool_call_end"):
                assert "tool_call_id" not in data

    @pytest.mark.asyncio
    async def test_unregistered_tool_input_keeps_identity_before_error(self):
        orch, ctx, provs, tools, hooks = _make_harness(
            responses=[
                _tool_response(("call-missing", "missing_tool", {"path": "original"})),
                _text_response("done"),
            ]
        )
        ctx.get_messages = AsyncMock(return_value=[])
        await orch.execute("go", ctx, provs, tools, hooks)
        input_event = next(
            data for event, data in hooks._emitted if event == "tool:pre"
        )
        result_event = next(
            data for event, data in hooks._emitted if event == "agent:tool_call_end"
        )
        assert (
            input_event["tool_call_id"]
            == input_event["call_id"]
            == result_event["call_id"]
            == "call-missing"
        )
        assert input_event["tool_input"] == {"path": "original"}
        assert result_event["error"] == "Unknown tool: missing_tool"
        native_events = [
            (event, data)
            for event, data in hooks._emitted
            if event in ("agent:tool_call_start", "agent:tool_call_end")
        ]
        assert [event for event, _ in native_events] == [
            "agent:tool_call_start",
            "agent:tool_call_end",
        ]
        for _, data in native_events:
            assert data["call_id"] == "call-missing"
            assert "tool_call_id" not in data
