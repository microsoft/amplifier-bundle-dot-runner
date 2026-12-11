"""Regression tests ensuring stale tool.last_line is cleared across the complete
tool-failure boundary (missing command, preparation error, non-zero exit, handler
timeout, engine-enforced timeout/cancellation, and exception), while preserving
prior tool.last_line for command substitution and preserving all-success
loop_restart routing.
"""

from __future__ import annotations

import asyncio
import errno
import json
import shlex
from pathlib import Path
from types import SimpleNamespace

import pytest

from amplifier_module_loop_pipeline import engine as engine_module
from amplifier_module_loop_pipeline.context import PipelineContext
from amplifier_module_loop_pipeline.dot_parser import parse_dot
from amplifier_module_loop_pipeline.engine import PipelineEngine
from amplifier_module_loop_pipeline.graph import Graph, Node
from amplifier_module_loop_pipeline.handlers import HandlerRegistry
from amplifier_module_loop_pipeline.handlers import tool as tool_module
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
    assert engine.node_outcomes["AdmissionMode"].context_updates == {
        "tool.last_line": ""
    }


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
    assert engine.node_outcomes["AdmissionMode"].context_updates == {
        "tool.last_line": ""
    }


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
    assert engine.node_outcomes["AdmissionMode"].context_updates == {
        "tool.last_line": ""
    }


@pytest.mark.asyncio
async def test_tool_handler_preserves_preparation_errors_and_clears_execution_failures(
    tmp_path: Path,
):
    """Returned failures clear the sentinel; preparation errors retain retry inputs."""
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

    # 2. Preparation errors propagate for retry classification (canonical §3.5).
    bad_logs = tmp_path / "not-a-dir"
    bad_logs.write_text("file")
    ctx_prep = PipelineContext()
    ctx_prep.set("tool.last_line", "interactive")
    with pytest.raises(OSError):
        await handler.execute(
            Node(
                id="prep_err", shape="parallelogram", attrs={"tool_command": "echo hi"}
            ),
            ctx_prep,
            graph,
            str(bad_logs),
        )
    assert ctx_prep.get("tool.last_line") == "interactive"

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


@pytest.mark.asyncio
@pytest.mark.parametrize("preparation", ["substitution", "mkdir", "command_write"])
@pytest.mark.parametrize("failure", ["transient_once", "exhausted", "terminal"])
@pytest.mark.parametrize("bounded", [False, True])
async def test_engine_preparation_retry_preserves_sentinel_until_terminal_failure(
    tmp_path: Path, monkeypatch, preparation: str, failure: str, bounded: bool
):
    """§3.5 retries raised preparation errors, not returned FAIL outcomes.

    Use the real retry ladder, handler and subprocess. Only the preparation
    operation fails; terminal cleanup must not erase a successful retry's input.
    """
    timeout_attr = ', timeout="5s"' if bounded else ""
    graph = parse_dot(
        f"""
        digraph preparation_retry {{
          Start [shape=Mdiamond];
          Exit [shape=Msquare];
          Producer [shape=parallelogram, tool_command="echo interactive"];
          Probe [shape=parallelogram, max_retries=1{timeout_attr},
                 tool_command="echo saw_${{tool.last_line}}"];
          Admission [shape=diamond];
          AdmissionError [shape=diamond];
          Recovered [shape=diamond];
          Start -> Producer -> Probe;
          Probe -> Admission [condition="context.tool.last_line=interactive"];
          Probe -> AdmissionError [condition="outcome=fail"];
          Probe -> Recovered [condition="outcome=success"];
          Admission -> Exit;
          AdmissionError -> Exit;
          Recovered -> Exit;
        }}
        """
    )
    calls = 0

    def maybe_fail():
        nonlocal calls
        calls += 1
        if failure == "terminal":
            raise ValueError("invalid preparation")
        if failure == "exhausted" or calls == 1:
            raise BlockingIOError(errno.EAGAIN, "transient preparation")

    if preparation == "substitution":
        original_substitute = tool_module.substitute_context

        def substitute(command, snapshot):
            if command.startswith("echo saw_"):
                maybe_fail()
            return original_substitute(command, snapshot)

        monkeypatch.setattr(tool_module, "substitute_context", substitute)
    elif preparation == "mkdir":
        original_makedirs = tool_module.os.makedirs

        def makedirs(path, *args, **kwargs):
            if Path(path).name == "Probe":
                maybe_fail()
            return original_makedirs(path, *args, **kwargs)

        # Patch only the handler's os reference: engine status/checkpoint writes
        # remain writable even when preparation fails persistently.
        monkeypatch.setattr(
            tool_module,
            "os",
            SimpleNamespace(
                path=tool_module.os.path,
                environ=tool_module.os.environ,
                makedirs=makedirs,
            ),
        )
    else:
        original_write = tool_module._write_file

        def write(path, content):
            if Path(path).parts[-2:] == ("Probe", "command.txt"):
                maybe_fail()
            return original_write(path, content)

        monkeypatch.setattr(tool_module, "_write_file", write)

    ctx = PipelineContext()
    logs_root = tmp_path / "logs"
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(logs_root),
    )
    result = await engine.run()
    probe = engine.node_outcomes["Probe"]
    recovered = failure == "transient_once"
    expected_status = StageStatus.SUCCESS if recovered else StageStatus.FAIL
    expected_sentinel = "saw_interactive" if recovered else ""
    assert result.status == StageStatus.SUCCESS
    assert calls == (1 if failure == "terminal" else 2)
    assert probe.attempt_count == calls
    assert probe.status == expected_status
    if not recovered:
        assert probe.failure_reason == (
            "invalid preparation"
            if failure == "terminal"
            else str(BlockingIOError(errno.EAGAIN, "transient preparation"))
        )
    assert probe.context_updates["tool.last_line"] == expected_sentinel
    assert ctx.get("tool.last_line") == expected_sentinel
    assert ctx.get("tool.output") == (
        "saw_interactive\n" if recovered else "interactive\n"
    )
    assert "Admission" not in engine.completed_nodes
    assert ("Recovered" in engine.completed_nodes) == recovered
    assert ("AdmissionError" in engine.completed_nodes) != recovered
    checkpoint = json.loads((logs_root / "checkpoint.json").read_text())
    assert checkpoint["context"]["tool.last_line"] == expected_sentinel
    status = json.loads((logs_root / "Probe" / "status.json").read_text())
    assert status["context_updates"]["tool.last_line"] == expected_sentinel


@pytest.mark.asyncio
async def test_engine_non_tool_preparation_failure_preserves_sentinel(tmp_path: Path):
    """Tool-specific final cleanup must not affect failures in other handlers."""

    class NonToolHandler:
        async def execute(self, node, context, graph, logs_root, *, engine=None):
            raise ValueError("non-tool preparation")

    registry = HandlerRegistry(HandlerContext())
    registry.register("non_tool", NonToolHandler())
    graph = parse_dot(
        """
        digraph non_tool_failure {
          Start [shape=Mdiamond];
          Exit [shape=Msquare];
          Probe [shape=box, type="non_tool", max_retries=1];
          Start -> Probe;
          Probe -> Exit [condition="outcome=fail"];
        }
        """
    )
    ctx = PipelineContext()
    ctx.set("tool.last_line", "keep_me")
    engine = PipelineEngine(
        graph=graph, context=ctx, handler_registry=registry, logs_root=str(tmp_path)
    )
    assert (await engine.run()).status == StageStatus.FAIL
    assert engine.node_outcomes["Probe"].attempt_count == 1
    assert engine.node_outcomes["Probe"].context_updates is None
    assert ctx.get("tool.last_line") == "keep_me"


@pytest.mark.asyncio
@pytest.mark.parametrize("entry", ["direct", "parallel", "manager"])
@pytest.mark.parametrize(
    "failure", ["once", "persistent", "terminal", "timeout", "none"]
)
async def test_nested_tool_preparation_failure_routes_without_retry(
    tmp_path: Path, monkeypatch, entry: str, failure: str
):
    """Nested callers retain single-attempt execution and failure-edge recovery."""
    graph = parse_dot(
        """
        digraph nested {
          Exit [shape=Msquare];
          Parallel [shape=component];
          Manager [shape=house, manager.max_cycles=1];
          Probe [shape=parallelogram, tool_command="echo saw_${tool.last_line}",
                 max_retries=3];
          Admission [shape=diamond];
          AdmissionError [shape=diamond];
          Recovered [shape=diamond];
          Parallel -> Probe;
          Manager -> Probe;
          Probe -> Admission [condition="context.tool.last_line=interactive"];
          Probe -> AdmissionError [condition="outcome=fail"];
          Probe -> Recovered [condition="outcome=success"];
          Admission -> Exit;
          AdmissionError -> Exit;
          Recovered -> Exit;
        }
        """
    )
    if failure == "timeout":
        graph.nodes["Probe"].attrs["tool_command"] = "exec sleep 2"
        graph.nodes["Probe"].attrs["timeout"] = 50
    original_write = tool_module._write_file
    original_select = engine_module.select_edge
    calls = 0
    routed = {}

    def write(path, content):
        nonlocal calls
        if Path(path).parts[-2:] == ("Probe", "command.txt"):
            calls += 1
            if failure == "terminal":
                raise ValueError("invalid preparation")
            if failure == "persistent" or (failure == "once" and calls == 1):
                raise BlockingIOError(errno.EAGAIN, "nested preparation")
        return original_write(path, content)

    def select(node_id, outcome, context, graph):
        # Observe the production boundary; selection itself remains real.
        routed[node_id] = (outcome, context.snapshot())
        return original_select(node_id, outcome, context, graph)

    monkeypatch.setattr(tool_module, "_write_file", write)
    monkeypatch.setattr(engine_module, "select_edge", select)
    parent = PipelineContext()
    parent.set("tool.last_line", "interactive")
    parent.set("tool.output", "prior output")
    registry = HandlerRegistry(HandlerContext())
    engine = PipelineEngine(
        graph=graph, context=parent, handler_registry=registry, logs_root=str(tmp_path)
    )
    child = parent.clone()
    if entry == "direct":
        result = await engine.run_subgraph("Probe", context=child)
    else:
        node = graph.nodes["Parallel" if entry == "parallel" else "Manager"]
        result = await registry.get(node).execute(
            node, parent, graph, str(tmp_path), engine=engine
        )

    assert calls == 1  # max_retries=3 does not add a nested retry ladder.
    assert result.status == StageStatus.SUCCESS
    expected_sentinel = "saw_interactive" if failure == "none" else ""
    probe, snapshot = routed["Probe"]
    assert probe.status == (
        StageStatus.SUCCESS if failure == "none" else StageStatus.FAIL
    )
    assert probe.context_updates["tool.last_line"] == expected_sentinel
    assert snapshot["tool.last_line"] == expected_sentinel
    assert snapshot["tool.output"] == (
        "saw_interactive\n" if failure == "none" else "prior output"
    )
    assert "Admission" not in routed
    assert ("AdmissionError" in routed) == (failure != "none")
    assert ("Recovered" in routed) == (failure == "none")
    if failure == "timeout":
        assert probe.failure_reason == "Timeout after 0.05s: exec sleep 2"
    elif failure != "none":
        assert probe.failure_reason == (
            "invalid preparation"
            if failure == "terminal"
            else str(BlockingIOError(errno.EAGAIN, "nested preparation"))
        )
    assert parent.get("tool.last_line") == "interactive"
    assert parent.get("tool.output") == "prior output"
    if entry == "direct":
        assert child.get("tool.last_line") == expected_sentinel
    elif entry == "parallel":
        assert parent.get("parallel.results")[0]["status"] == "success"
    else:
        assert parent.get("manager.last_child_status") == "success"
        assert parent.get("manager.cycles_completed") == 1


@pytest.mark.asyncio
async def test_nested_non_tool_exception_keeps_early_return_and_sentinel(
    tmp_path: Path,
):
    """Do not broaden the nested tool normalization to other handler errors."""
    calls = 0

    class NonToolHandler:
        async def execute(self, node, context, graph, logs_root, *, engine=None):
            nonlocal calls
            calls += 1
            raise ValueError("non-tool preparation")

    registry = HandlerRegistry(HandlerContext())
    registry.register("non_tool", NonToolHandler())
    graph = parse_dot(
        """
        digraph nested_non_tool {
          Probe [shape=box, type="non_tool", max_retries=3];
          Recovery [shape=parallelogram, tool_command="echo wrong_recovery"];
          Probe -> Recovery [condition="outcome=fail"];
        }
        """
    )
    ctx = PipelineContext()
    ctx.set("tool.last_line", "keep_me")
    engine = PipelineEngine(
        graph=graph, context=ctx, handler_registry=registry, logs_root=str(tmp_path)
    )
    result = await engine.run_subgraph("Probe")
    assert calls == 1
    assert result.status == StageStatus.FAIL
    assert result.failure_reason == "Subgraph node 'Probe' raised: non-tool preparation"
    assert result.context_updates is None
    assert ctx.get("tool.last_line") == "keep_me"
    assert not (tmp_path / "Recovery").exists()


@pytest.mark.asyncio
async def test_nested_tool_cancellation_propagates_after_reaping(tmp_path, monkeypatch):
    """Nested normalization must not catch cancellation or orphan its child."""
    original_spawn = asyncio.create_subprocess_shell
    spawned = asyncio.Event()
    children = []

    async def spawn(*args, **kwargs):
        child = await original_spawn(*args, **kwargs)
        children.append(child)
        spawned.set()
        return child

    monkeypatch.setattr(asyncio, "create_subprocess_shell", spawn)
    graph = parse_dot(
        """
        digraph nested_cancel {
          Probe [shape=parallelogram, tool_command="exec sleep 5"];
          Recovery [shape=parallelogram, tool_command="echo wrong_recovery"];
          Probe -> Recovery [condition="outcome=fail"];
        }
        """
    )
    parent = PipelineContext()
    parent.set("tool.last_line", "keep_parent")
    child = parent.clone()
    engine = PipelineEngine(
        graph=graph,
        context=parent,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(tmp_path),
    )
    task = asyncio.create_task(engine.run_subgraph("Probe", context=child))
    await asyncio.wait_for(spawned.wait(), timeout=2)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert len(children) == 1
    assert children[0].returncode is not None
    assert child.get("tool.last_line") == ""
    assert parent.get("tool.last_line") == "keep_parent"
    assert not (tmp_path / "Recovery").exists()


@pytest.mark.asyncio
@pytest.mark.parametrize("exit_code", [0, 1])
@pytest.mark.parametrize(
    "sentinel_update",
    [
        pytest.param({}, id="absent"),
        pytest.param({"tool.last_line": "fresh_route"}, id="fresh"),
        pytest.param({"tool.last_line": ""}, id="empty"),
        pytest.param({"tool.last_line": None}, id="null"),
        pytest.param({"tool.last_line": False}, id="false"),
        pytest.param({"tool.last_line": 0}, id="zero"),
    ],
)
async def test_terminal_tool_failure_preserves_status_file_updates(
    tmp_path: Path, exit_code: int, sentinel_update: dict
):
    """C2 / Appendix C: fresh verdict updates win; only an absent sentinel clears.

    Exercise a real tool-written status file, the override reader, finalization,
    routing and durable records together. A truthiness-based default must not
    erase explicitly supplied falsey values either.
    """
    graph = parse_dot(
        """
        digraph status_precedence {
          Start [shape=Mdiamond];
          Exit [shape=Msquare];
          Probe [shape=parallelogram, tool_command="true"];
          A_Explicit [shape=diamond];
          Z_Fallback [shape=diamond];
          Start -> Probe;
          Probe -> A_Explicit
            [condition="outcome=fail && context.tool.last_line=fresh_route"];
          Probe -> Z_Fallback [condition="outcome=fail"];
          A_Explicit -> Exit;
          Z_Fallback -> Exit;
        }
        """
    )
    updates = {"payload": "preserve_me", **sentinel_update}
    envelope = {
        "outcome": "fail",
        "context_updates": updates,
        "notes": "Fresh explicit verdict, not stale stdout",
    }
    logs_root = tmp_path / "logs"
    status_path = logs_root / "Probe" / "status.json"
    # The handler creates its stage directory first. The brief delay makes the
    # real file observably newer than the attempt's freshness floor.
    graph.nodes["Probe"].attrs["tool_command"] = (
        f"sleep 0.02; printf %s {shlex.quote(json.dumps(envelope))}"
        f" > {shlex.quote(str(status_path))}; echo ordinary_stdout; exit {exit_code}"
    )
    ctx = PipelineContext()
    ctx.set("tool.last_line", "stale_prior")
    ctx.set("tool.output", "prior output")
    engine = PipelineEngine(
        graph=graph,
        context=ctx,
        handler_registry=HandlerRegistry(HandlerContext()),
        logs_root=str(logs_root),
    )

    result = await engine.run()
    probe = engine.node_outcomes["Probe"]
    expected_updates = {"tool.last_line": "", **updates}
    expected_sentinel = expected_updates["tool.last_line"]
    explicit_route = expected_sentinel == "fresh_route"
    assert result.status == StageStatus.SUCCESS
    assert probe.status == StageStatus.FAIL
    assert probe.is_explicit is True
    assert probe.notes == envelope["notes"]
    assert probe.context_updates == expected_updates
    assert ctx.get("tool.last_line") == expected_sentinel
    assert ctx.get("payload") == "preserve_me"
    assert ctx.get("tool.output") == (
        "ordinary_stdout\n" if exit_code == 0 else "prior output"
    )
    assert ("A_Explicit" in engine.completed_nodes) == explicit_route
    assert ("Z_Fallback" in engine.completed_nodes) != explicit_route
    for path in (
        status_path,
        logs_root / f"iteration_{engine.iteration_count}" / "Probe" / "status.json",
    ):
        recorded = json.loads(path.read_text())
        assert recorded["outcome"] == "fail"
        assert recorded["is_explicit"] is True
        assert recorded["notes"] == envelope["notes"]
        assert recorded["context_updates"] == expected_updates
    checkpoint = json.loads((logs_root / "checkpoint.json").read_text())
    assert checkpoint["context"]["tool.last_line"] == expected_sentinel
    assert checkpoint["context"]["payload"] == "preserve_me"
