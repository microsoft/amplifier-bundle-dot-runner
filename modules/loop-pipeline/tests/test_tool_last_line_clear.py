"""Regression tests verifying ToolHandler and loop_restart clear stale tool.last_line."""

from __future__ import annotations

import pytest

from amplifier_module_loop_pipeline.context import PipelineContext
from amplifier_module_loop_pipeline.dot_parser import parse_dot
from amplifier_module_loop_pipeline.engine import PipelineEngine
from amplifier_module_loop_pipeline.graph import Graph, Node
from amplifier_module_loop_pipeline.handlers import HandlerRegistry
from amplifier_module_loop_pipeline.handlers.context import HandlerContext
from amplifier_module_loop_pipeline.handlers.tool import ToolHandler
from amplifier_module_loop_pipeline.outcome import StageStatus


@pytest.mark.asyncio
async def test_tool_failure_clears_stale_last_line(tmp_path):
    """A failing tool must clear tool.last_line so an earlier tool's sentinel cannot misfire."""
    ctx = PipelineContext()
    ctx.set("tool.last_line", "interactive")
    handler = ToolHandler()
    node = Node(id="FailTool", shape="parallelogram", attrs={"tool_command": "exit 1"})
    graph = Graph(name="t", nodes={"FailTool": node}, edges=[])
    outcome = await handler.execute(node, ctx, graph, str(tmp_path))
    assert outcome.status == StageStatus.FAIL
    assert ctx.get("tool.last_line") == ""
    assert outcome.context_updates.get("tool.last_line") == ""


@pytest.mark.asyncio
async def test_tool_timeout_clears_stale_last_line(tmp_path):
    """A timed-out tool must clear tool.last_line."""
    ctx = PipelineContext()
    ctx.set("tool.last_line", "reserved")
    handler = ToolHandler()
    node = Node(
        id="SlowTool",
        shape="parallelogram",
        attrs={"tool_command": "sleep 5", "timeout": "100"},
    )
    graph = Graph(name="t", nodes={"SlowTool": node}, edges=[])
    outcome = await handler.execute(node, ctx, graph, str(tmp_path))
    assert outcome.status == StageStatus.FAIL
    assert ctx.get("tool.last_line") == ""
    assert outcome.context_updates.get("tool.last_line") == ""


@pytest.mark.asyncio
async def test_stale_last_line_does_not_hijack_failed_admission_mode(tmp_path):
    """End-to-end repro of the Lean-discovered AdmissionMode alphabetical tiebreak bug."""
    dot = """
    digraph repro {
      Start [shape=Mdiamond];
      Exit [shape=Msquare];
      Producer [shape=parallelogram, tool_command="echo interactive"];
      AdmissionMode [shape=parallelogram, tool_command="exit 1"];
      Admission [shape=parallelogram, tool_command="echo WRONG_ROUTE"];
      AdmissionError [shape=parallelogram, tool_command="echo RIGHT_ROUTE"];
      Start -> Producer;
      Producer -> AdmissionMode;
      AdmissionMode -> Admission [condition="context.tool.last_line=interactive"];
      AdmissionMode -> AdmissionError [condition="outcome=fail"];
      Admission -> Exit;
      AdmissionError -> Exit;
    }
    """
    graph = parse_dot(dot)
    ctx = PipelineContext()
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(tmp_path / "logs"),
    )
    outcome = await engine.run()
    assert outcome.is_success
    assert "AdmissionError" in engine.completed_nodes
    assert "Admission" not in engine.completed_nodes


@pytest.mark.asyncio
async def test_loop_restart_clears_stale_last_line(tmp_path):
    """loop_restart must clear tool.last_line so the restarted cycle starts clean."""
    flag = tmp_path / "ran_once"
    dot = f"""
    digraph loop_repro {{
      Start [shape=Mdiamond];
      Exit [shape=Msquare];
      Gate [shape=parallelogram, tool_command="if [ ! -f {flag} ]; then touch {flag}; echo kickback; else exit 1; fi"];
      Kickback [shape=parallelogram, tool_command="echo refined"];
      Fallback [shape=parallelogram, tool_command="echo caught_fail"];
      Start -> Gate;
      Gate -> Kickback [condition="context.tool.last_line=kickback"];
      Gate -> Fallback [condition="outcome=fail"];
      Kickback -> Gate [loop_restart="true"];
      Fallback -> Exit;
    }}
    """
    graph = parse_dot(dot)
    ctx = PipelineContext()
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(tmp_path / "logs"),
    )
    outcome = await engine.run()
    assert outcome.is_success
    assert "Fallback" in engine.completed_nodes
