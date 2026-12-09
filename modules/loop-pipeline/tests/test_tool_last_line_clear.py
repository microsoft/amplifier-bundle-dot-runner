"""Regression tests ensuring stale tool.last_line is cleared across the complete
tool-failure boundary (missing command, preparation error, non-zero exit, handler
timeout, engine-enforced timeout/cancellation, and exception), while preserving
prior tool.last_line for command substitution and preserving all-success
loop_restart routing.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from amplifier_module_loop_pipeline.context import PipelineContext
from amplifier_module_loop_pipeline.dot_parser import parse_dot
from amplifier_module_loop_pipeline.engine import PipelineEngine
from amplifier_module_loop_pipeline.graph import Graph, Node
from amplifier_module_loop_pipeline.handlers import HandlerRegistry
from amplifier_module_loop_pipeline.handlers.context import HandlerContext
from amplifier_module_loop_pipeline.handlers.tool import ToolHandler
from amplifier_module_loop_pipeline.outcome import StageStatus


def _stale_repro_dot(failing_node_attrs: str) -> str:
    return f"""
    digraph repro {{
      Start [shape=Mdiamond];
      Exit [shape=Msquare];
      Producer [shape=parallelogram, tool_command="echo interactive"];
      AdmissionMode [shape=parallelogram, {failing_node_attrs}];
      Admission [shape=parallelogram, tool_command="echo WRONG_ROUTE"];
      AdmissionError [shape=parallelogram, tool_command="echo RIGHT_ROUTE"];

      Start -> Producer;
      Producer -> AdmissionMode;
      AdmissionMode -> Admission [condition="context.tool.last_line=interactive"];
      AdmissionMode -> AdmissionError [condition="outcome=fail"];
      Admission -> Exit;
      AdmissionError -> Exit;
    }}
    """


@pytest.mark.asyncio
async def test_engine_enforced_tool_timeout_clears_stale_last_line(tmp_path: Path):
    """Engine-enforced tool timeout cancels ToolHandler externally and must clear
    stale tool.last_line so AdmissionMode routes to AdmissionError, not Admission.
    """
    graph = parse_dot(_stale_repro_dot('tool_command="exec sleep 2", timeout="100ms"'))
    ctx = PipelineContext()
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(tmp_path / "logs"),
    )

    outcome = await engine.run()
    assert outcome.status == StageStatus.SUCCESS
    assert "AdmissionError" in engine.completed_nodes
    assert "Admission" not in engine.completed_nodes
    assert engine.node_outcomes["AdmissionMode"].status == StageStatus.FAIL
    assert engine.node_outcomes["AdmissionMode"].failure_reason == "timeout"
    assert engine.node_outcomes["AdmissionMode"].context_updates == {"tool.last_line": ""}


@pytest.mark.asyncio
async def test_engine_missing_tool_command_clears_stale_last_line(tmp_path: Path):
    """Missing tool_command (canonical §4.10) must clear stale tool.last_line."""
    graph = parse_dot(_stale_repro_dot('tool_command=""'))
    ctx = PipelineContext()
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(tmp_path / "logs"),
    )

    outcome = await engine.run()
    assert outcome.status == StageStatus.SUCCESS
    assert "AdmissionError" in engine.completed_nodes
    assert "Admission" not in engine.completed_nodes
    assert engine.node_outcomes["AdmissionMode"].status == StageStatus.FAIL
    assert engine.node_outcomes["AdmissionMode"].context_updates == {"tool.last_line": ""}


@pytest.mark.asyncio
async def test_engine_nonzero_exit_clears_stale_last_line(tmp_path: Path):
    """Non-zero tool exit must clear stale tool.last_line."""
    graph = parse_dot(_stale_repro_dot('tool_command="exit 1"'))
    ctx = PipelineContext()
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(tmp_path / "logs"),
    )

    outcome = await engine.run()
    assert outcome.status == StageStatus.SUCCESS
    assert "AdmissionError" in engine.completed_nodes
    assert "Admission" not in engine.completed_nodes
    assert engine.node_outcomes["AdmissionMode"].status == StageStatus.FAIL
    assert engine.node_outcomes["AdmissionMode"].context_updates == {"tool.last_line": ""}


@pytest.mark.asyncio
async def test_tool_handler_failure_paths_clear_stale_last_line(tmp_path: Path):
    """Direct ToolHandler.execute failure paths all clear tool.last_line to ""."""
    handler = ToolHandler()
    graph = Graph(name="g", nodes={}, edges=[])

    # 1. Missing tool_command
    ctx_missing = PipelineContext()
    ctx_missing.set("tool.last_line", "interactive")
    out_missing = await handler.execute(
        Node(id="missing", shape="parallelogram", attrs={"tool_command": ""}),
        ctx_missing,
        graph,
        str(tmp_path),
    )
    assert out_missing.status == StageStatus.FAIL
    assert ctx_missing.get("tool.last_line") == ""
    assert out_missing.context_updates == {"tool.last_line": ""}

    # 2. Pre-subprocess preparation error (logs_root points to a regular file)
    bad_logs = tmp_path / "not-a-dir"
    bad_logs.write_text("file")
    ctx_prep = PipelineContext()
    ctx_prep.set("tool.last_line", "interactive")
    out_prep = await handler.execute(
        Node(id="prep_err", shape="parallelogram", attrs={"tool_command": "echo hi"}),
        ctx_prep,
        graph,
        str(bad_logs),
    )
    assert out_prep.status == StageStatus.FAIL
    assert ctx_prep.get("tool.last_line") == ""
    assert out_prep.context_updates == {"tool.last_line": ""}

    # 3. Non-zero exit
    ctx_fail = PipelineContext()
    ctx_fail.set("tool.last_line", "interactive")
    out_fail = await handler.execute(
        Node(id="fail", shape="parallelogram", attrs={"tool_command": "exit 1"}),
        ctx_fail,
        graph,
        str(tmp_path),
    )
    assert out_fail.status == StageStatus.FAIL
    assert ctx_fail.get("tool.last_line") == ""
    assert out_fail.context_updates == {"tool.last_line": ""}

    # 4. Handler-level timeout
    ctx_to = PipelineContext()
    ctx_to.set("tool.last_line", "interactive")
    out_to = await handler.execute(
        Node(
            id="timeout_node",
            shape="parallelogram",
            attrs={"tool_command": "exec sleep 2", "timeout": "100"},
        ),
        ctx_to,
        graph,
        str(tmp_path),
    )
    assert out_to.status == StageStatus.FAIL
    assert ctx_to.get("tool.last_line") == ""
    assert out_to.context_updates == {"tool.last_line": ""}

    # 5. External cancellation clears tool.last_line, reaps child, and re-raises
    ctx_cancel = PipelineContext()
    ctx_cancel.set("tool.last_line", "interactive")
    task = asyncio.create_task(
        handler.execute(
            Node(
                id="cancel_node",
                shape="parallelogram",
                attrs={"tool_command": "exec sleep 5"},
            ),
            ctx_cancel,
            graph,
            str(tmp_path),
        )
    )
    await asyncio.sleep(0.08)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert ctx_cancel.get("tool.last_line") == ""


@pytest.mark.asyncio
async def test_tool_handler_preserves_prior_last_line_for_command_substitution(
    tmp_path: Path,
):
    """A succeeding tool referencing ${tool.last_line} still reads the prior tool's value."""
    dot = """
    digraph subst {
      Start [shape=Mdiamond];
      Exit [shape=Msquare];
      First [shape=parallelogram, tool_command="echo hello_world"];
      Second [shape=parallelogram, tool_command="echo saw_${tool.last_line}"];
      Start -> First -> Second -> Exit;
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
    assert outcome.status == StageStatus.SUCCESS
    assert ctx.get("tool.last_line") == "saw_hello_world"


@pytest.mark.asyncio
async def test_all_success_loop_restart_preserves_tool_last_line(tmp_path: Path):
    """All-success graph: Producer -> loop_restart=true -> Diamond router reading
    tool.last_line must remain unchanged (no breaking reset on loop_restart).
    """
    dot = """
    digraph restart_compat {
      Start [shape=Mdiamond];
      Exit [shape=Msquare];
      Producer [shape=parallelogram, tool_command="echo keep_me"];
      Router [shape=diamond];
      Matched [shape=parallelogram, tool_command="echo MATCHED"];
      Fallback [shape=parallelogram, tool_command="echo FALLBACK"];

      Start -> Producer;
      Producer -> Router [loop_restart="true"];
      Router -> Matched [condition="context.tool.last_line=keep_me"];
      Router -> Fallback;
      Matched -> Exit;
      Fallback -> Exit;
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
    assert outcome.status == StageStatus.SUCCESS
    assert "Matched" in engine.completed_nodes
    assert "Fallback" not in engine.completed_nodes
