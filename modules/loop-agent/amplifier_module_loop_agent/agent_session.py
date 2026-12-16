"""Core agentic loop for the coding agent.

Spec coverage: LOOP-001 through LOOP-023, STOP-001 through STOP-005,
ARCH-007, ARCH-008, EVENT-001 through EVENT-009, ERR-001 through ERR-013,
SHUT-001 through SHUT-009.

The AgentSession is the heart of the orchestrator. It holds conversation
state, dispatches tool calls, manages events, and enforces limits.
The core loop follows the spec's exact cadence:
    build request -> call LLM -> check tools -> execute -> repeat
"""

from __future__ import annotations

import asyncio
import inspect
import logging
import time
import uuid
from typing import Any

from amplifier_core.events import (
    CONTENT_BLOCK_END,
    CONTENT_BLOCK_START,
    TOOL_POST,
    TOOL_PRE,
)
from amplifier_core.llm_errors import ContextLengthError, LLMError
from amplifier_core.message_models import (
    ChatRequest,
    ChatResponse,
    Message,
    TextBlock,
    ThinkingBlock,
    ToolSpec,
)
from amplifier_core.models import ToolResult

from .config import SessionConfig
from .environment import build_environment_context
from .events import (
    AGENT_ASSISTANT_TEXT_DELTA,
    AGENT_ASSISTANT_TEXT_END,
    AGENT_ASSISTANT_TEXT_START,
    AGENT_AWAITING_INPUT,
    AGENT_CONTEXT_WARNING,
    AGENT_ERROR,
    AGENT_LOOP_DETECTION,
    AGENT_SESSION_END,
    AGENT_SESSION_START,
    AGENT_STEERING_INJECTED,
    AGENT_TOOL_CALL_END,
    AGENT_TOOL_CALL_OUTPUT_DELTA,
    AGENT_TOOL_CALL_START,
    AGENT_TURN_LIMIT,
    AGENT_USER_INPUT,
    PROVIDER_ERROR,
    PROVIDER_REQUEST,
    PROVIDER_RESPONSE,
)
from .loop_detection import LoopDetector
from .messages import convert_history_to_messages
from .state import SessionState, SessionStateMachine
from .steering import FollowUpQueue, SteeringQueue
from .system_prompt import build_system_prompt, discover_project_docs
from .tool_registry import ToolRegistry
from .tool_content import effective_rich_result, rich_result_copy, safe_presentation
from .turns import (
    AssistantTurn,
    SessionHistory,
    SteeringTurn,
    ToolResultsTurn,
    UserTurn,
)

logger = logging.getLogger(__name__)


# Canonical provider IDs, shared by AgentSession (project-doc / env-context
# filtering) and AgentOrchestrator (provider-default base-prompt selection).
KNOWN_PROVIDERS = ("anthropic", "openai", "gemini")

# Compound provider names that legitimately contain a KNOWN_PROVIDERS family
# name as a substring, but identify a genuinely DISTINCT, differently
# configured provider (different auth, different endpoint) that must never be
# absorbed into that family's canonical identity. E.g. "azure-openai" contains
# "openai" as a substring, but Azure OpenAI is not the same mounted provider as
# plain OpenAI -- silently treating them as equivalent causes a wrong-provider
# misroute. Checked before the substring scan below so these names resolve to
# None (unrecognised) rather than a same-named but incorrect canonical family.
_DISTINCT_COMPOUND_PROVIDERS = (
    "azure-openai",
    "azure_openai",
    "azureopenai",
    # Subscription-provider expansion (idea-transfer from microsoft/
    # amplifier-bundle-attractor#322, credited in this feature's commit):
    # "openai-chatgpt" pairs the "openai" family name with a distinguishing
    # qualifier exactly like "azure-openai" above, and names a genuinely
    # distinct, differently-configured provider (OAuth device-code auth
    # against the undocumented chatgpt.com backend API, not an OPENAI_API_KEY
    # against api.openai.com) -- it must not be silently absorbed into
    # "openai"'s canonical identity (which would load the openai-toned
    # system prompt / apply the wrong doc-discovery rules by accident
    # rather than by an explicit prompt_profile/system_prompt choice -- see
    # __init__.py's _resolve_base_prompt).
    "openai-chatgpt",
    "openai_chatgpt",
)


def canonical_provider(raw: str | None) -> str | None:
    """Normalise a raw provider name to a canonical ID (anthropic/openai/gemini).

    Bundle composition may yield provider names like "provider-anthropic" or
    "Provider-OpenAI"; this returns the canonical ID via case-insensitive
    substring match, or None when the provider cannot be identified.

    Compound names that pair a KNOWN_PROVIDERS family name with a
    distinguishing qualifier (e.g. "azure-openai") are deliberately excluded
    from the substring match: they name a distinct, differently configured
    provider and must not be silently absorbed into the base family's
    canonical identity (see _DISTINCT_COMPOUND_PROVIDERS).
    """
    if not raw:
        return None
    lower = raw.lower()
    if any(compound in lower for compound in _DISTINCT_COMPOUND_PROVIDERS):
        return None
    for canonical in KNOWN_PROVIDERS:
        if canonical in lower:
            return canonical
    return None


def mounted_provider_module_name(provider: Any) -> str | None:
    """The MODULE name a mounted provider object declares for itself.

    Every provider module in this ecosystem carries a class-level ``name``
    naming its own module family -- ``OpenAIProvider.name == "openai"``,
    ``AnthropicProvider.name == "anthropic"`` -- and puts that same string on
    the errors and events it emits.  It is therefore the provider's own answer
    to "what am I", independent of the KEY it happens to be mounted under.

    That distinction is the whole point (EXTENSIONS.md Sec 36 addendum,
    2026-09-07).  A configured provider INSTANCE (``terra``, ``luna``) is
    mounted under its instance id via amplifier-core's ``instance_id`` remap,
    so the mount key is an alias the family cannot be read out of --
    ``canonical_provider("terra")`` is ``None``.  Reading the family off the
    live object instead keeps the two facts an instance run needs honest: the
    Layer-1 base prompt matches the model actually called, and a persisted
    ``provider:response`` can name who served it.

    Returns ``None`` for any object that declares no string ``name`` (a bare
    test double, a mock), so every caller must still tolerate not knowing --
    guessing a family here would be exactly the silent substitution this
    addendum exists to remove.
    """
    declared = getattr(provider, "name", None)
    return declared if isinstance(declared, str) and declared else None


def mounted_provider_default_model(provider: Any) -> str | None:
    """The model a mounted provider object will call when asked for none.

    Every provider module here resolves its own ``default_model`` from its
    mount config (``OpenAIProvider.__init__``:
    ``self.default_model = self.config.get("default_model", DEFAULT_MODEL)``),
    which for a configured INSTANCE is the ``default_model`` that instance's
    settings entry carries -- ``gpt-5.6-terra`` for ``terra``.  loop-agent
    never sends a model on the request, so this IS the model the call will
    use, and therefore the only honest thing to report as "what served it".

    Same ``None``-for-unknowable contract as
    :func:`mounted_provider_module_name`: a test double answering every
    attribute with another mock declares no string default_model, and
    reporting its repr as a model name would be worse than reporting nothing.
    """
    declared = getattr(provider, "default_model", None)
    return declared if isinstance(declared, str) and declared else None


def provider_instance_id(mount_key: str | None, module_name: str | None) -> str | None:
    """The configured INSTANCE id this mount is, or ``None`` if it is not one.

    A configured provider instance (``terra``, ``luna``) reaches a spawned
    child as a mount whose KEY is the instance id while the mounted object
    still declares its own module family (``openai``) -- that is exactly what
    amplifier-core's ``instance_id`` remap does (``_session_init``: the
    provider self-mounts at its module's default name, then core REMAPS the
    mount to ``instance_id``).  So "the mount key is not this module's own
    name" IS the instance signal, read off the two facts the session already
    holds rather than re-reading settings from inside the worker.

    Two things are deliberately NOT instances:

    * an identical key (``openai`` mounted as ``openai``);
    * a mere NAMING VARIANT of the same family (``provider-openai``,
      ``Provider-OpenAI``) -- ``canonical_provider`` resolves those back to
      the family, and reporting one as an instance id would invent a
      configured instance that does not exist.  ``canonical_provider`` is
      also what returns ``None`` for a real instance id (``terra``), which is
      what makes the two cases separable at all.

    Returns ``None`` whenever either half is unknown: a session that cannot
    tell must say so, never guess (same contract as
    :func:`mounted_provider_module_name`).
    """
    if not mount_key or not module_name:
        return None
    if mount_key == module_name:
        return None
    if canonical_provider(mount_key) == module_name:
        return None
    return mount_key


class AgentSession:
    """Manages a single coding agent session with the core agentic loop.

    Holds conversation history, state machine, and configuration.
    Persists across multiple process_input() calls so history carries over.
    """

    def __init__(
        self,
        config: SessionConfig,
        provider: Any,
        tools: dict[str, Any] | ToolRegistry,
        hooks: Any,
        steering_queue: SteeringQueue | None = None,
        follow_up_queue: FollowUpQueue | None = None,
        coordinator: Any = None,
        provider_name: str = "",
        model: str = "",
        context: Any = None,
        provider_module_name: str | None = None,
    ) -> None:
        self._config = config
        self._provider = provider
        self._tools: ToolRegistry = (
            tools if isinstance(tools, ToolRegistry) else ToolRegistry.from_dict(tools)
        )
        self._hooks = hooks
        self._coordinator = coordinator
        self._state_machine = SessionStateMachine()
        self._history = SessionHistory()
        self._session_id = str(uuid.uuid4())
        self._session_started = False
        self._steering_queue = steering_queue or SteeringQueue()
        self._follow_up_queue = follow_up_queue or FollowUpQueue()
        self._loop_detector = LoopDetector(window_size=config.loop_detection_window)
        self._current_depth = config.current_depth
        self._provider_name = provider_name
        self._model = model
        #: The mounted provider's OWN module name (see
        #: :func:`mounted_provider_module_name`).  For a module-named mount
        #: this simply repeats ``provider_name``; for an instance mount
        #: (``terra``) it is the family that mount is an instance OF
        #: (``openai``).  Resolved from the live provider object when the
        #: caller did not supply it, so no call site can forget it.
        self._provider_module_name = provider_module_name or (
            mounted_provider_module_name(provider)
        )
        self._use_streaming = self._detect_streaming_support()
        self._follow_up_depth = 0  # Tracks recursion depth for SESSION_END timing
        self._tracked_processes: set[Any] = set()  # M-7: running tool subprocesses
        # EXTENSIONS.md 35 -- completion-envelope inputs.  These two are
        # CUMULATIVE session-lifetime counters, not per-invocation ones: the
        # orchestrator snapshots them before an invocation and diffs after, so
        # a session reused across several execute() calls still reports a
        # per-invocation turn_count and a per-invocation cancellation signal.
        self._provider_call_count = 0
        self._cooperative_cancel_count = 0
        # Terminal condition of the MOST RECENT invocation.  Reset at the top of
        # every process_input() so a prior invocation's ending can never
        # classify this one's lifecycle status.
        self._termination_reason = "natural"
        # support#497: the Orchestrator protocol's ``context`` argument (the
        # PARENT session's mounted ContextManager). For a fidelity="full" spawn,
        # foundation's spawn path seeds prior-turn messages onto THIS session's
        # own mounted context via ``set_messages`` BEFORE execute() is ever
        # called (see AgentOrchestrator._execute_session, which threads it
        # through here). Stored, not consumed yet -- ``_hydrate_history_from_context``
        # reads it back exactly once, from the top of the first process_input()
        # call, so seeded history always precedes turn 1's own UserTurn. See
        # that method for the full mechanism and the system-message decision.
        self._context = context
        self._context_hydrated = False

    # ------------------------------------------------------------------
    # Streaming detection
    # ------------------------------------------------------------------

    def _detect_streaming_support(self) -> bool:
        """Check if the provider supports streaming via an async generator.

        Uses inspect.isasyncgenfunction to distinguish real async generator
        .stream() methods from auto-generated mock attributes.  This is
        safe with both production providers and test mocks.
        """
        stream_fn = getattr(self._provider, "stream", None)
        return stream_fn is not None and inspect.isasyncgenfunction(stream_fn)

    # ------------------------------------------------------------------
    # Provider call dispatch (streaming vs non-streaming)
    # ------------------------------------------------------------------

    def _provider_identity(self) -> dict[str, Any]:
        """Who is about to serve / just served this call.

        The SAME five keys on both ``provider:request`` and
        ``provider:response`` so a persisted stream can be read either way
        round, and every value normalized to ``None`` rather than a bare
        empty string (an empty string reads as "known to be blank"; ``None``
        reads as "this session could not determine it", which is the honest
        state for a bare test double).

        The five, and why each is its own key rather than something a reader
        derives:

        * ``provider`` -- the mount KEY the node addressed. Kept as-is; it is
          what a graph's ``llm_provider`` attribute says, so a reader can
          join the event back to the DOT that asked for it.
        * ``provider_module`` -- the family that mount is an instance OF,
          read off the live object (:func:`mounted_provider_module_name`).
        * ``provider_instance`` -- the configured instance id, or ``None``
          when this mount is not an instance at all
          (:func:`provider_instance_id`). Derivable from the previous two
          ONLY if the reader also knows the naming-variant rule, which is
          exactly the kind of inference this event exists to retire.
        * ``model`` -- what this session will actually call.
        * ``reasoning_effort`` -- the effort that rides on the request
          (``ChatRequest.reasoning_effort`` below, from the same
          ``self._config``), ``None`` when the node declared none. A run's
          cost is unreadable without it: the same model at ``high`` and at
          ``low`` are different price/latency regimes, and the node-matrix
          rows that vary effort could otherwise only be told apart by
          trusting the matrix file rather than the run's own evidence.
        """
        return {
            "provider": self._provider_name or None,
            "provider_module": self._provider_module_name or None,
            "provider_instance": provider_instance_id(
                self._provider_name or None, self._provider_module_name or None
            ),
            "model": self._model or None,
            "reasoning_effort": self._config.reasoning_effort or None,
        }

    async def _call_provider(self, request: ChatRequest) -> dict[str, Any]:
        """Call the provider, choosing streaming or non-streaming path.

        Returns a normalised dict with keys:
          text, reasoning, reasoning_signature, tool_calls (list[dict]),
          raw_tool_calls (original ToolCall objects for execution),
          usage (Usage object or None), usage_data (dict for events).
        """
        if self._use_streaming:
            return await self._call_provider_streaming(request)
        return await self._call_provider_complete(request)

    @staticmethod
    def _extract_response_id(response: ChatResponse) -> str | None:
        """Extract response_id from a ChatResponse.

        Checks for a top-level ``response_id`` extra field first, then
        falls back to ``metadata.response_id``.  Returns None when the
        provider does not supply one.
        """
        # Pydantic extra fields (provider passes response_id= directly)
        rid = getattr(response, "response_id", None)
        if rid is not None:
            return str(rid)
        # Fallback: metadata dict
        meta = getattr(response, "metadata", None)
        if meta and isinstance(meta, dict):
            rid = meta.get("response_id")
            if rid is not None:
                return str(rid)
        return None

    async def _call_provider_complete(self, request: ChatRequest) -> dict[str, Any]:
        """Non-streaming path: call provider.complete() and extract fields."""
        response: ChatResponse = await self._provider.complete(request)

        text = self._extract_text(response)
        reasoning = self._extract_reasoning(response)
        reasoning_sig = self._extract_reasoning_signature(response)
        usage = response.usage
        usage_data = usage.model_dump() if usage else {}
        response_id = self._extract_response_id(response)

        tool_calls: list[dict[str, Any]] = []
        raw_tool_calls: list[Any] = []
        if response.tool_calls:
            raw_tool_calls = list(response.tool_calls)
            tool_calls = [
                {"id": tc.id, "name": tc.name, "arguments": tc.arguments}
                for tc in response.tool_calls
            ]

        return {
            "text": text,
            "reasoning": reasoning,
            "reasoning_signature": reasoning_sig,
            "tool_calls": tool_calls,
            "raw_tool_calls": raw_tool_calls,
            "usage": usage,
            "usage_data": usage_data,
            "response_id": response_id,
        }

    async def _call_provider_streaming(self, request: ChatRequest) -> dict[str, Any]:
        """Streaming path: consume provider.stream(), emitting delta events.

        Emits ASSISTANT_TEXT_START before any deltas, ASSISTANT_TEXT_DELTA
        for each content chunk, and ASSISTANT_TEXT_END with the full text
        and reasoning when the stream completes.

        Captures both text content and reasoning/thinking content from
        stream chunks to preserve reasoning for thinking-enabled models
        (Claude extended thinking, OpenAI o-series).
        """
        await self._hooks.emit(AGENT_ASSISTANT_TEXT_START, {})

        full_text = ""
        full_reasoning = ""
        reasoning_signature: str | None = None
        tool_calls: list[dict[str, Any]] = []
        usage_data: dict[str, Any] = {}

        async for chunk in self._provider.stream(request):
            # Accumulate text content
            content = chunk.get("content")
            if content:
                full_text += content
                await self._hooks.emit(AGENT_ASSISTANT_TEXT_DELTA, {"delta": content})

            # Accumulate reasoning/thinking content
            thinking = chunk.get("thinking") or chunk.get("reasoning")
            if thinking:
                full_reasoning += thinking

            # Capture reasoning signature (for multi-turn Anthropic thinking)
            chunk_sig = chunk.get("reasoning_signature") or chunk.get("signature")
            if chunk_sig:
                reasoning_signature = chunk_sig

            # Accumulate tool calls
            chunk_tool_calls = chunk.get("tool_calls")
            if chunk_tool_calls:
                tool_calls.extend(chunk_tool_calls)

            # Capture usage data
            chunk_usage = chunk.get("usage")
            if chunk_usage:
                usage_data = chunk_usage

        # Emit text end with full assembled text and reasoning
        text_end_data: dict[str, Any] = {"text": full_text}
        if full_reasoning:
            text_end_data["reasoning"] = full_reasoning
        await self._hooks.emit(AGENT_ASSISTANT_TEXT_END, text_end_data)

        # Build ToolCall-like objects for the execution path
        raw_tool_calls: list[Any] = []
        if tool_calls:
            from types import SimpleNamespace

            raw_tool_calls = [
                SimpleNamespace(
                    id=tc["id"],
                    name=tc["name"],
                    arguments=tc["arguments"],
                )
                for tc in tool_calls
            ]

        return {
            "text": full_text,
            "reasoning": full_reasoning if full_reasoning else None,
            "reasoning_signature": reasoning_signature,
            "tool_calls": tool_calls,
            "raw_tool_calls": raw_tool_calls,
            "usage": None,
            "usage_data": usage_data,
            "response_id": None,  # Streaming path: no ChatResponse object
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def termination_reason(self) -> str:
        """Terminal condition of the most recent invocation.

        One of ``natural``, ``cancelled``, ``max_turns``, ``context_limit``,
        ``awaiting_input`` or ``tool_round_limit``.  Read by the orchestrator to
        classify the EXTENSIONS.md 35 completion envelope's lifecycle status.
        """
        return self._termination_reason

    async def process_input(self, prompt: str) -> str:
        """Process a user input through the agentic loop.

        Appends user turn, calls LLM in a loop interleaved with tool
        execution, and returns the final text response.  The loop exits
        on natural completion (no tool calls), round limit, or turn limit.
        """
        # support#497: hydrate seeded cross-node history from the mounted
        # context BEFORE anything else this invocation does -- in particular
        # before the current prompt's own UserTurn is appended below, so
        # seeded history always precedes it.  Runs at most once per session
        # (see _hydrate_history_from_context's own guard), so a session
        # reused across several process_input() calls (follow-ups, steering,
        # resume_with_input) never re-seeds on turn 2+.
        await self._hydrate_history_from_context()

        # EXTENSIONS.md 35: per-invocation reset -- a prior invocation's
        # terminal condition must never classify this one.
        self._termination_reason = "natural"
        # Emit session_start once (spec: SESSION_START on session creation)
        if not self._session_started:
            self._session_started = True
            await self._hooks.emit(
                AGENT_SESSION_START, {"session_id": self._session_id}
            )

        self._state_machine.submit()  # IDLE -> PROCESSING

        # Record user turn
        self._history.append(UserTurn(content=prompt))
        await self._hooks.emit(AGENT_USER_INPUT, {"content": prompt})

        # Drain steering before first LLM call (spec STEER-001)
        await self._drain_steering()

        round_count = 0
        last_text = ""

        # Per-provider max_tool_rounds_per_provider is accessible via
        # config.max_tool_rounds_per_provider but the loop uses the global
        # max_tool_rounds_per_input as the spec primitive; per-provider
        # limits are an optional extension (M-4) for future wiring.
        _max_rounds = self._config.max_tool_rounds_per_input

        # Spec STOP-002: <=0 means unlimited. Use the same guard the spec
        # pseudocode describes: "IF max > 0 AND round_count >= max: BREAK".
        while _max_rounds <= 0 or round_count < _max_rounds:
            # Checkpoint 1: Graceful cancellation at top of loop
            if self._is_cancelled():
                self._termination_reason = "cancelled"
                self._cooperative_cancel_count += 1
                self._state_machine.complete()
                await self._emit_session_end()
                return await self._process_follow_ups(last_text)

            # Check session-wide turn limit
            if (
                self._config.max_turns > 0
                and self._history.turn_count >= self._config.max_turns
            ):
                self._termination_reason = "max_turns"
                await self._hooks.emit(
                    AGENT_TURN_LIMIT,
                    {"total_turns": self._history.turn_count},
                )
                break

            # Build LLM request
            messages = self._convert_history_to_messages()
            tool_specs = self._get_tool_definitions()
            request = ChatRequest(
                messages=messages,
                tools=tool_specs,
                tool_choice="auto",
                reasoning_effort=self._config.reasoning_effort,
            )

            # Emit provider:request before LLM call.
            #
            # Carries the model (issue #64): this event is persisted per
            # worker session (hooks-pipeline-observability's
            # PERSISTED_SESSION_EVENTS), and its persisted timestamp is the
            # START of one LLM call -- the matching provider:response is its
            # END. An empty payload made every call in the stream
            # indistinguishable, so a multi-hour node could not be attributed
            # to a model at all. `self._model` is this session's resolved
            # model name ("" when the provider default was taken, normalized
            # to None here rather than persisting a bare empty string).
            await self._hooks.emit(PROVIDER_REQUEST, self._provider_identity())

            # Call LLM — streaming or non-streaming based on provider capability
            try:
                # EXTENSIONS.md 35 turn_count: count ATTEMPTED provider calls,
                # so a call that raises still shows up in the envelope.
                self._provider_call_count += 1
                call_result = await self._call_provider(request)
            except ContextLengthError as e:
                self._termination_reason = "context_limit"
                # Spec Appendix B / STOP-005: ContextLengthError is handled
                # separately from other non-retryable errors.  Emit a context
                # warning (reusing AGENT_CONTEXT_WARNING) and return to IDLE
                # so the session stays usable — do NOT close it.
                await self._emit_provider_error(e)
                await self._emit_error(str(e))
                await self._hooks.emit(
                    AGENT_CONTEXT_WARNING,
                    {
                        "message": str(e),
                        "context_length_exceeded": True,
                    },
                )
                self._state_machine.complete()  # PROCESSING -> IDLE
                return await self._process_follow_ups(last_text)
            except LLMError as e:
                await self._emit_provider_error(e)
                await self._emit_error(str(e))
                if not e.retryable:
                    # Other non-retryable errors (e.g. auth) → CLOSED
                    self._state_machine.fatal_error()
                    await self._emit_session_end()
                    raise
                raise
            except Exception as e:
                # Generic unexpected error → CLOSED
                await self._emit_error(str(e))
                self._state_machine.fatal_error()
                await self._emit_session_end()
                raise

            # Checkpoint 2: Immediate cancellation after provider call
            if self._is_immediate_cancel():
                self._termination_reason = "cancelled"
                self._cooperative_cancel_count += 1
                self._state_machine.complete()
                await self._emit_session_end()
                return await self._process_follow_ups(last_text)

            text = call_result["text"]
            reasoning = call_result["reasoning"]
            reasoning_sig = call_result["reasoning_signature"]
            tool_calls = call_result["tool_calls"]
            usage = call_result["usage"]
            usage_data = call_result["usage_data"]
            response_id = call_result.get("response_id")

            # Emit provider:response after LLM call with usage data AND the
            # identity of who served it (EXTENSIONS.md Sec 36 addendum,
            # 2026-09-07 -- the telemetry gap that made a misroute silent).
            #
            # Measured: node-matrix run 20260907T081003Z, row `ca-terra`.  The
            # node declared llm_provider="terra" llm_model="gpt-5.6-terra",
            # every one of its 142 provider:response events carried usage and
            # nothing else, and the run was in fact served by Anthropic
            # Sonnet.  Proving that took reading Anthropic-shaped usage KEYS
            # (`cache_creation_input_tokens`) and fitting $11.19 against a
            # price table -- forensics, on a question the event should simply
            # answer.  It now does: `provider` is the mount key the node
            # addressed, `provider_module` the family that mount is an
            # instance OF, `provider_instance` the configured instance id (or
            # None when the mount is not one), `model` what it was configured
            # to call, and `reasoning_effort` the effort the request carries.
            await self._hooks.emit(
                PROVIDER_RESPONSE, {"usage": usage_data, **self._provider_identity()}
            )

            # Emit content_block events for thinking blocks (core events
            # consumed by hooks-streaming-ui for real-time display)
            if reasoning:
                await self._hooks.emit(
                    CONTENT_BLOCK_START,
                    {"block_type": "thinking", "block_index": 0},
                )
                await self._hooks.emit(
                    CONTENT_BLOCK_END,
                    {
                        "block_index": 0,
                        "total_blocks": 1,
                        "block": {"type": "thinking", "thinking": reasoning},
                        "usage": usage_data,
                    },
                )

            # Check context window usage (spec Section 5.5)
            await self._check_context_usage()

            if text:
                last_text = text

            # Record assistant turn
            tool_calls_data = []
            if tool_calls:
                tool_calls_data = [
                    {
                        "id": tc["id"],
                        "name": tc["name"],
                        "arguments": tc["arguments"],
                    }
                    for tc in tool_calls
                ]
            self._history.append(
                AssistantTurn(
                    content=text,
                    tool_calls=tool_calls_data,
                    reasoning=reasoning,
                    reasoning_signature=reasoning_sig,
                    usage=usage,
                    response_id=response_id,
                )
            )

            # Emit assistant_text_end (spec EVENT-003)
            # (Streaming path already emitted START/DELTA/END; non-streaming
            # emits only END here.)
            if not self._use_streaming:
                text_end_data: dict[str, Any] = {"text": text}
                if reasoning:
                    text_end_data["reasoning"] = reasoning
                await self._hooks.emit(AGENT_ASSISTANT_TEXT_END, text_end_data)

            # Natural completion: no tool calls
            if not tool_calls:
                # Detect if the model is asking the user a question
                if self._looks_like_question(text):
                    self._termination_reason = "awaiting_input"
                    self._state_machine.await_input()  # PROCESSING -> AWAITING_INPUT
                    await self._hooks.emit(
                        AGENT_AWAITING_INPUT,
                        {"text": text, "session_id": self._session_id},
                    )
                    # Do NOT emit session_end or process follow-ups.
                    # Host decides: answer via resume_with_input() or close.
                    return text
                else:
                    self._state_machine.complete()  # PROCESSING -> IDLE
                    # SESSION_END emitted after follow-ups are fully drained
                    return await self._process_follow_ups(text)

            # Execute tools in parallel
            raw_tool_calls = call_result["raw_tool_calls"]
            results = await self._execute_tool_calls(raw_tool_calls)
            self._history.append(ToolResultsTurn(results=results))
            round_count += 1

            # EXTENSIONS.md 35 (2026-09-06 addendum): the post-batch
            # verdict-terminates-the-invocation gate that used to sit here is
            # DELETED.  It keyed on a tool the WAVE 5 repair (2026-08-30)
            # removed repo-wide, so it could never fire again; the loop now
            # continues to the next provider call exactly as it does for any
            # other tool batch.  The taught verdict channel is the spec's own
            # status.json (canonical Sec 4.5 / Appendix C, EXTENSIONS.md 41),
            # which lives entirely outside this loop.

            # Record tool calls for loop detection
            if self._config.enable_loop_detection:
                for tc in raw_tool_calls:
                    self._loop_detector.record(tc.name, tc.arguments)

            # Drain steering after each tool round (spec STEER-002)
            await self._drain_steering()

            # Check for loop detection (spec Section 2.10)
            await self._check_loop_detection()

        # Round limit reached
        self._termination_reason = "tool_round_limit"
        await self._hooks.emit(AGENT_TURN_LIMIT, {"round_count": round_count})
        self._state_machine.complete()  # PROCESSING -> IDLE
        # SESSION_END emitted after follow-ups are fully drained
        return await self._process_follow_ups(last_text)

    # ------------------------------------------------------------------
    # Provider name resolution (spec Section 3: Provider-Aligned Toolsets)
    # ------------------------------------------------------------------

    # Canonical provider IDs for flexible matching
    _KNOWN_PROVIDERS = KNOWN_PROVIDERS

    def _resolve_provider_id(self) -> str | None:
        """Resolve raw provider name to a canonical provider ID.

        Bundle composition may yield provider names like
        "provider-anthropic" or "Provider-OpenAI".  This method
        normalises them to a canonical ID ("anthropic", "openai",
        "gemini") so that project doc discovery and environment
        context use the correct provider-specific behaviour.

        Returns None when the provider cannot be identified.

        Falls back to the mounted provider's own module name when the mount
        KEY yields nothing -- an instance mount (``terra``) is keyed by an
        alias no canonical family can be read out of, and returning None
        there would silently drop provider-specific doc discovery for every
        instance-routed node.
        """
        return canonical_provider(self._provider_name) or canonical_provider(
            self._provider_module_name
        )

    # ------------------------------------------------------------------
    # System prompt assembly (spec PROV-002: rebuilt every LLM call)
    # ------------------------------------------------------------------

    def _build_system_prompt_text(self) -> str:
        """Assemble the 5-layer system prompt.

        Layers:
          1. Base prompt from config
          2. Environment context (working dir, platform, git, model)
          3. Tool descriptions (from mounted tools)
          4. Project docs (AGENTS.md, provider-specific files)
          5. User instructions override (highest priority, spec §6.2)
        """
        import os

        # Resolve canonical provider ID for doc filtering
        provider_id = self._resolve_provider_id()

        # Layer 1: Base prompt — comes ONLY from config.system_prompt (set directly,
        # or loaded by AgentOrchestrator.execute() from system_prompt_file before the
        # session is created). loop-agent does NOT consume the bundle's context.include
        # files for the base — that channel is for ADDITIVE context, not Layer-1
        # (proven empirically in core 1.6.0; the prior assumption was wrong). The
        # provider base prompt (nlspec §6.1 ProviderProfile) MUST therefore be supplied
        # via system_prompt / system_prompt_file in session.orchestrator.config.
        # See docs/designs/layer-1-profile-owned-system-prompt.md.
        base_prompt = self._config.system_prompt
        if not base_prompt:
            # Fail-loud: an empty Layer-1 is a configuration error, not a
            # recoverable runtime condition.  The silent stub ("You are a
            # coding agent.") was masking misconfiguration and causing
            # hallucination + over-fragmentation in synthesis.
            # Fix: add system_prompt_file: context/system-<provider>.md to
            # session.orchestrator.config in the agent YAML or profile.
            # See docs/designs/layer-1-profile-owned-system-prompt.md §C.
            raise RuntimeError(
                "Layer-1 base prompt is empty: session was created with no "
                "system_prompt in orchestrator config and no system_prompt_file "
                "that resolved to content. "
                "Add system_prompt_file: context/system-<provider>.md to the "
                "agent's session.orchestrator.config. "
                "See docs/designs/layer-1-profile-owned-system-prompt.md."
            )

        # Layer 2: Environment context
        working_dir = self._config.working_dir or os.getcwd()
        environment = build_environment_context(
            working_dir=working_dir,
            provider_name=self._provider_name or None,
            model=self._model or None,
        )

        # Layer 3: Tool descriptions
        tool_lines: list[str] = []
        for tool in self._tools.values():
            desc = getattr(tool, "description", "") or ""
            tool_lines.append(f"- **{tool.name}**: {desc}")
        tool_descriptions = "\n".join(tool_lines)

        # Layer 4: Project docs (uses resolved canonical provider ID)
        project_docs = discover_project_docs(
            working_dir=working_dir,
            provider_id=provider_id,
        )

        # Layer 5: User instructions override
        user_override = self._config.user_instructions or None

        return build_system_prompt(
            base_prompt=base_prompt,
            environment=environment,
            tool_descriptions=tool_descriptions,
            project_docs=project_docs,
            user_override=user_override,
        )

    # ------------------------------------------------------------------
    # Seeded cross-node history (support#497)
    # ------------------------------------------------------------------

    async def _hydrate_history_from_context(self) -> None:
        """Replay prior-turn messages seeded on the mounted context, once.

        THE BUG (support#497): for a ``fidelity="full"`` spawn, the
        loop-pipeline engine's backend carries a thread's prior (instruction,
        output) exchanges and hands them to foundation's spawn path, which
        seeds them onto THIS session's own mounted context via
        ``child_context.set_messages(parent_messages)`` -- BEFORE this
        orchestrator's ``execute()`` is ever called
        (``amplifier_foundation.bundle._prepared.PreparedBundle.spawn``).
        AgentSession, however, keeps its own independent ``SessionHistory``
        and never read that mounted context back -- ``coordinator.get("context")``
        / ``context.get_messages()`` appeared nowhere -- so the seeded messages
        were vestigial: they reached the mount, never the provider request
        built by ``_convert_history_to_messages``. Live evidence from the
        ticket: "Restored 2 messages to context" followed by "Final message
        count for API: 1".

        THE FIX: read them back here and replay them into ``self._history``
        as ordinary turns, so they flow through the exact same
        ``_convert_history_to_messages`` path every other turn does.

        Runs AT MOST ONCE per session (``self._context_hydrated`` guard) --
        called from the top of every ``process_input()``, but a session
        persists across multiple calls (follow-ups, steering,
        ``resume_with_input``) and seeded history belongs only at turn 1,
        before the first prompt's own ``UserTurn``.

        System-message handling: loop-agent rebuilds its OWN 5-layer system
        prompt fresh on EVERY request (spec PROV-002) and
        ``_convert_history_to_messages`` already strips ANY ``role="system"``
        message out of the assembled list before prepending that fresh one
        (see below) -- a replayed system message would be silently discarded
        downstream regardless. Skipping it HERE instead is the honest
        choice: it documents the decision at the point it's made, and avoids
        burning a ``SessionHistory`` slot (and ``max_turns`` / turn-count
        budget) on a turn that could never surface to the model.

        Honest failure: a context present but whose ``get_messages()`` raises,
        or returns something other than a list, is logged as a loud warning
        and treated as "nothing to replay" -- degraded continuity, never a
        crashed node. A per-message shape that cannot be safely replayed
        (missing/unknown role, non-dict entry) is skipped individually and
        counted, rather than fabricated or allowed to raise.
        """
        if self._context_hydrated:
            return
        self._context_hydrated = True  # exactly once, success or failure

        context = self._context
        if context is None or not hasattr(context, "get_messages"):
            return

        try:
            messages = await context.get_messages()
        except Exception:
            logger.warning(
                "loop-agent: context.get_messages() raised while seeding "
                "cross-node history (fidelity='full' continuity) -- "
                "proceeding without seeded history for this node.",
                exc_info=True,
            )
            return

        if not isinstance(messages, list) or not messages:
            return

        seeded = 0
        skipped = 0
        for message in messages:
            if not isinstance(message, dict):
                skipped += 1
                continue
            role = message.get("role")
            content = message.get("content", "")
            if not isinstance(content, str):
                content = str(content)
            if role == "system":
                # Own Layer-1 framing is rebuilt fresh every request and any
                # stored system message is stripped before the request is
                # built (see _convert_history_to_messages) -- replaying it
                # would be inert at best. Skip explicitly rather than
                # silently round-tripping a turn that can never surface.
                continue
            if role == "user":
                self._history.append(UserTurn(content=content))
                seeded += 1
            elif role == "assistant":
                # Only text is replayed -- never a seeded message's tool_calls
                # (if present): this session has no correlated ToolResultsTurn
                # to pair with a replayed tool call, and fabricating one would
                # hand the provider a dangling tool_use with no result.
                self._history.append(AssistantTurn(content=content))
                seeded += 1
            else:
                # tool-role (or any other/unknown role) entries cannot be
                # safely replayed without a correlated tool_call_id from a
                # matching AssistantTurn in THIS session's own history --
                # never fabricate one. Degraded continuity, not a crash.
                skipped += 1

        if skipped:
            logger.warning(
                "loop-agent: %d seeded context message(s) could not be "
                "replayed into session history (unsupported role/shape); "
                "%d replayed.",
                skipped,
                seeded,
            )
        if seeded:
            logger.info(
                "loop-agent: seeded %d prior-turn message(s) from the "
                "mounted context into session history before turn 1 "
                "(fidelity='full' continuity, support#497).",
                seeded,
            )

    # ------------------------------------------------------------------
    # History -> Messages conversion
    # ------------------------------------------------------------------

    def _convert_history_to_messages(self) -> list[Message]:
        """Convert typed turn history to Message objects for ChatRequest.

        Delegates to the messages module which handles system-first
        ordering, content blocks, and ThinkingBlock preservation.
        Then prepends the system prompt as the first message.

        Applies the tool-result retention window
        (``config.tool_result_retention_turns``, default 20) on the way
        through: tool results older than the window are replaced by a stub
        so a long node visit's per-call payload PLATEAUS instead of growing
        with every tool call. This is the one place it can be applied
        correctly -- it is the single seam every provider request is built
        through (the loop's own request, and ``_check_context_usage``'s
        estimate, which therefore measures what is actually SENT rather
        than what history happens to hold). See specs/EXTENSIONS.md Sec 45.
        """
        messages = convert_history_to_messages(
            self._history,
            tool_result_retention_turns=self._config.tool_result_retention_turns,
        )

        # Rebuild system prompt every iteration (spec PROV-002)
        system_text = self._build_system_prompt_text()
        system_msg = Message(role="system", content=system_text)

        # Prepend system message, removing any existing system messages
        # (they'll be rebuilt fresh each time)
        non_system = [m for m in messages if m.role != "system"]
        return [system_msg] + non_system

    # ------------------------------------------------------------------
    # Tool definitions
    # ------------------------------------------------------------------

    def _get_tool_definitions(self) -> list[ToolSpec] | None:
        """Convert mounted tools to ToolSpec list for ChatRequest."""
        if not self._tools:
            return None
        return [
            ToolSpec(
                name=tool.name,
                description=tool.description,
                parameters=tool.input_schema,
            )
            for tool in self._tools.values()
        ]

    # ------------------------------------------------------------------
    # Tool execution
    # ------------------------------------------------------------------

    async def _execute_tool_calls(self, tool_calls: list) -> list[ToolResult]:
        """Execute tool calls, parallel or sequential based on config.

        Uses asyncio.gather() when supports_parallel_tool_calls is True
        AND there are multiple tool calls (spec Section 3.2).

        EXTENSIONS.md 35 (2026-09-06 addendum): the sequential-batch ordering
        barrier that used to carve out an exception here is DELETED.  It keyed
        on a tool the WAVE 5 repair (2026-08-30) removed repo-wide, so its
        exception branch was unreachable; batch semantics are now uniformly the
        ordinary spec Section 3.2 ones for every tool.
        """
        use_parallel = self._config.supports_parallel_tool_calls and len(tool_calls) > 1

        if use_parallel:
            try:
                results = await asyncio.gather(
                    *[self._execute_single_tool(tc) for tc in tool_calls]
                )
                return list(results)
            except asyncio.CancelledError:
                # Immediate cancel during tool execution:
                # Synthesize cancelled results for ALL tool calls to maintain
                # tool_use/tool_result pairing (provider API contract)
                logger.info("Tool execution cancelled - synthesizing cancelled results")
                return [
                    ToolResult(
                        success=False,
                        output="Tool execution was cancelled by user",
                    )
                    for _ in tool_calls
                ]
        else:
            results: list[ToolResult] = []
            for tc in tool_calls:
                result = await self._execute_single_tool(tc)
                results.append(result)
            return results

    async def _execute_single_tool(self, tool_call: Any) -> ToolResult:
        """Execute a single tool call. Never raises — errors become results."""
        # Register tool with cancellation token for visibility
        if self._coordinator:
            cancellation = getattr(self._coordinator, "cancellation", None)
            if cancellation and hasattr(cancellation, "register_tool_start"):
                cancellation.register_tool_start(tool_call.id, tool_call.name)

        try:
            return await self._execute_single_tool_inner(tool_call)
        finally:
            # Unregister tool from cancellation token
            if self._coordinator:
                cancellation = getattr(self._coordinator, "cancellation", None)
                if cancellation and hasattr(cancellation, "register_tool_complete"):
                    cancellation.register_tool_complete(tool_call.id)

    @staticmethod
    def _validate_tool_arguments(
        tool: Any, arguments: dict[str, Any] | None
    ) -> str | None:
        """Validate tool arguments against the tool's input_schema.

        Checks required field presence and basic type conformance.
        Returns None on success or an error message string describing
        all validation failures.

        This is a lightweight validator (no jsonschema dependency).
        """
        schema = getattr(tool, "input_schema", None)
        if not schema or not isinstance(schema, dict):
            return None  # No schema to validate against

        args = arguments or {}

        errors: list[str] = []

        # Check required fields
        required = schema.get("required", [])
        properties = schema.get("properties", {})
        for field_name in required:
            if field_name not in args:
                field_schema = properties.get(field_name, {})
                field_type = field_schema.get("type", "any")
                field_desc = field_schema.get("description", "")
                hint = f" ({field_desc})" if field_desc else ""
                errors.append(
                    f"Missing required field '{field_name}' (type: {field_type}){hint}"
                )

        # Basic type checking for present fields
        _JSON_SCHEMA_TYPE_MAP = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict,
        }
        for field_name, value in args.items():
            if field_name in properties:
                expected_type_str = properties[field_name].get("type")
                if expected_type_str and expected_type_str in _JSON_SCHEMA_TYPE_MAP:
                    expected_type = _JSON_SCHEMA_TYPE_MAP[expected_type_str]
                    if not isinstance(value, expected_type):
                        errors.append(
                            f"Field '{field_name}' expected type "
                            f"'{expected_type_str}', got '{type(value).__name__}'"
                        )

        if errors:
            error_list = "; ".join(errors)
            return (
                f"Validation error for tool '{tool.name}': {error_list}. "
                f"Please fix the arguments and try again."
            )
        return None

    async def _execute_single_tool_inner(self, tool_call: Any) -> ToolResult:
        """Inner tool execution logic. Never raises — errors become results."""
        # Core tool:pre event (consumed by hooks-streaming-ui for display)
        await self._hooks.emit(
            TOOL_PRE,
            {
                "tool_name": tool_call.name,
                "tool_input": tool_call.arguments,
                "tool_call_id": tool_call.id,
                "call_id": tool_call.id,
            },
        )
        # Agent-specific event (for orchestrator-level tracking)
        await self._hooks.emit(
            AGENT_TOOL_CALL_START,
            {"tool_name": tool_call.name, "call_id": tool_call.id},
        )

        start_time = time.monotonic()

        tool = self._tools.get(tool_call.name)
        if tool is None:
            duration_ms = (time.monotonic() - start_time) * 1000
            error_msg = f"Unknown tool: {tool_call.name}"
            await self._hooks.emit(
                AGENT_TOOL_CALL_END,
                {
                    "call_id": tool_call.id,
                    "error": error_msg,
                    "duration_ms": duration_ms,
                },
            )
            return ToolResult(success=False, output=error_msg)

        # Validate arguments against tool's JSON Schema (spec Section 3.8 step 2)
        validation_error = self._validate_tool_arguments(tool, tool_call.arguments)
        if validation_error is not None:
            duration_ms = (time.monotonic() - start_time) * 1000
            await self._hooks.emit(
                AGENT_TOOL_CALL_END,
                {
                    "call_id": tool_call.id,
                    "error": validation_error,
                    "duration_ms": duration_ms,
                },
            )
            return ToolResult(success=False, output=validation_error)

        rich_result = None
        try:
            result = await tool.execute(tool_call.arguments)
            duration_ms = (time.monotonic() - start_time) * 1000

            # Core canonical content is separate from ordinary output. Snapshot
            # privately; hooks/events receive Core's image-safe presentation only.
            rich_result = rich_result_copy(result)
            raw_output = (
                safe_presentation(rich_result)
                if rich_result is not None else result.get_serialized_output()
            )

            # Emit tool:post for hooks (truncation, logging, etc.)
            post_result = await self._hooks.emit(
                TOOL_POST,
                {
                    "tool_name": tool_call.name,
                    "tool_input": tool_call.arguments,
                    "result": raw_output,
                    "tool_call_id": tool_call.id,
                    "call_id": tool_call.id,
                },
            )

            # If a hook modified the result (e.g. truncation), use the
            # modified output for the LLM while preserving full output
            # in the event stream.
            #
            # amplifier-core's HookRegistry.emit() (hooks.rs) never returns
            # action="modify" to *this* caller: Modify is a handler-to-handler
            # chaining mechanism only -- inside emit()'s dispatch loop, each
            # Modify result's data REPLACES current_data for the next handler,
            # but the action returned to the caller of emit() always collapses
            # to "continue" (or deny/ask_user/inject_context, if some handler
            # in the chain requested one of those). Gating on
            # `post_result.action == "modify"` here can therefore never fire
            # -- it is what silently discarded every hooks-tool-truncation
            # modification since fc85653 (amplifier-support#485, PR #318).
            #
            # The correct read: post_result.data IS the (possibly
            # hook-modified) merged event data, delivered under action=
            # "continue" in the normal case. Because Modify REPLACES
            # current_data rather than merging it, a hook that returns a
            # partial data dict can drop "result" entirely -- it is NOT
            # guaranteed present, so this must be a guarded read, not a
            # dict index.
            llm_output = raw_output
            modified_result = (
                post_result.data.get("result")
                if isinstance(post_result.data, dict)
                else None
            )
            if isinstance(modified_result, str) and modified_result != raw_output:
                llm_output = modified_result
                # Loudness: a hook silently no-op'ing here (as it did for
                # months, undetected) is the actual incident. Make every
                # real application of a tool:post modification observable.
                logger.debug(
                    "tool:post hook modified output for %s: %d -> %d chars",
                    tool_call.name,
                    len(raw_output),
                    len(modified_result),
                )

            # Emit tool output delta for UI streaming (spec TOOL_CALL_OUTPUT_DELTA)
            await self._hooks.emit(
                AGENT_TOOL_CALL_OUTPUT_DELTA,
                {
                    "tool_name": tool_call.name,
                    "tool_call_id": tool_call.id,
                    "delta": raw_output,
                    "is_final": True,
                },
            )

            # Emit agent:tool_call_end with FULL untruncated output
            await self._hooks.emit(
                AGENT_TOOL_CALL_END,
                {
                    "call_id": tool_call.id,
                    "output": raw_output,
                    "duration_ms": duration_ms,
                },
            )

            # Return result with potentially truncated output for LLM
            if rich_result is not None:
                return effective_rich_result(rich_result, raw_output, post_result)
            return ToolResult(success=result.success, output=llm_output)
        except Exception as e:
            duration_ms = (time.monotonic() - start_time) * 1000
            error_msg = (
                "Rich tool result processing failed; no pixels sent."
                if rich_result is not None
                else f"Tool error ({tool_call.name}): {e}"
            )
            logger.error(error_msg)
            # Emit tool output delta even on errors
            await self._hooks.emit(
                AGENT_TOOL_CALL_OUTPUT_DELTA,
                {
                    "tool_name": tool_call.name,
                    "tool_call_id": tool_call.id,
                    "delta": error_msg,
                    "is_final": True,
                },
            )
            await self._hooks.emit(
                AGENT_TOOL_CALL_END,
                {
                    "call_id": tool_call.id,
                    "error": error_msg,
                    "duration_ms": duration_ms,
                },
            )
            return ToolResult(success=False, output=error_msg)

    # ------------------------------------------------------------------
    # Question detection (spec Section 2.3: AWAITING_INPUT)
    # ------------------------------------------------------------------

    @staticmethod
    def _looks_like_question(text: str) -> bool:
        """Detect if model text looks like a question directed at the user.

        Heuristic: strip trailing whitespace, markdown formatting, and
        code fences. If the cleaned text ends with '?', treat it as a
        question. This intentionally errs on the side of caution --
        only text that clearly ends as a question triggers AWAITING_INPUT.
        """
        if not text or not text.strip():
            return False

        cleaned = text.rstrip()
        lines = cleaned.split("\n")

        # Walk backwards past empty lines and code fences
        for line in reversed(lines):
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("```"):
                continue
            return stripped.endswith("?")

        return False

    async def resume_with_input(self, answer: str) -> str:
        """Resume from AWAITING_INPUT state with the user's answer.

        Transitions AWAITING_INPUT -> PROCESSING -> IDLE and then calls
        process_input() with the user's answer as the new prompt.

        Args:
            answer: The user's response to the agent's question.

        Returns:
            The agent's response after processing the answer.

        Raises:
            InvalidTransitionError: If not in AWAITING_INPUT state.
        """
        self._state_machine.resume_input()  # AWAITING_INPUT -> PROCESSING
        self._state_machine.complete()  # PROCESSING -> IDLE
        return await self.process_input(answer)

    # ------------------------------------------------------------------
    # Content extraction
    # ------------------------------------------------------------------

    def _extract_text(self, response: ChatResponse) -> str:
        """Extract text content from a ChatResponse's content blocks."""
        if not response.content:
            return ""
        parts = []
        for block in response.content:
            if isinstance(block, TextBlock):
                parts.append(block.text)
        return "\n\n".join(parts) if parts else ""

    def _extract_reasoning(self, response: ChatResponse) -> str | None:
        """Extract reasoning/thinking content from a ChatResponse."""
        if not response.content:
            return None
        parts = []
        for block in response.content:
            if isinstance(block, ThinkingBlock):
                parts.append(block.thinking)
        return "\n\n".join(parts) if parts else None

    def _extract_reasoning_signature(self, response: ChatResponse) -> str | None:
        """Extract ThinkingBlock signature for multi-turn preservation."""
        if not response.content:
            return None
        for block in response.content:
            if isinstance(block, ThinkingBlock) and block.signature:
                return block.signature
        return None

    # ------------------------------------------------------------------
    # Graceful shutdown (spec SHUT-001 through SHUT-009)
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # Process tracking (M-7)
    # ------------------------------------------------------------------

    def register_process(self, process: Any) -> None:
        """Track a running tool subprocess for shutdown cleanup."""
        self._tracked_processes.add(process)

    def unregister_process(self, process: Any) -> None:
        """Remove a completed subprocess from tracking."""
        self._tracked_processes.discard(process)

    _DEFAULT_PROCESS_TIMEOUT = 2.0  # seconds before SIGKILL

    async def shutdown(self, *, process_timeout: float | None = None) -> None:
        """Gracefully shut down the session.

        Spec ERR-015 / M-7: Cancel in-flight work, terminate tracked
        tool subprocesses (SIGTERM then SIGKILL), emit session_end,
        transition to CLOSED. Idempotent — safe to call multiple times.
        """
        if self._state_machine.state == SessionState.CLOSED:
            return

        # Terminate tracked tool subprocesses (M-7)
        timeout = (
            process_timeout
            if process_timeout is not None
            else self._DEFAULT_PROCESS_TIMEOUT
        )
        await self._terminate_tracked_processes(timeout)

        # Transition to CLOSED from any non-CLOSED state
        if self._state_machine.state == SessionState.PROCESSING:
            self._state_machine.fatal_error()
        elif self._state_machine.state == SessionState.AWAITING_INPUT:
            self._state_machine.abort()
        else:
            # IDLE → CLOSED
            self._state_machine.close()
        await self._emit_session_end()

    async def _terminate_tracked_processes(self, timeout: float) -> None:
        """Send SIGTERM to tracked processes, then SIGKILL after timeout."""
        processes = list(self._tracked_processes)
        self._tracked_processes.clear()

        for proc in processes:
            # Skip already-exited processes
            if getattr(proc, "returncode", None) is not None:
                continue
            try:
                proc.terminate()
                logger.info(
                    "Sent SIGTERM to tool process %s",
                    getattr(proc, "pid", "?"),
                )
            except (OSError, ProcessLookupError):
                continue

            # Wait for graceful exit, then force-kill
            try:
                await asyncio.wait_for(proc.wait(), timeout=timeout)
            except (asyncio.TimeoutError, Exception):
                try:
                    proc.kill()
                    logger.warning(
                        "Sent SIGKILL to tool process %s after %.1fs timeout",
                        getattr(proc, "pid", "?"),
                        timeout,
                    )
                except (OSError, ProcessLookupError):
                    pass

    # ------------------------------------------------------------------
    # Cancellation checks (spec Section 2.4, C-5)
    # ------------------------------------------------------------------

    def _is_cancelled(self) -> bool:
        """Check if graceful cancellation has been requested."""
        if self._coordinator is None:
            return False
        cancellation = getattr(self._coordinator, "cancellation", None)
        if cancellation is None:
            return False
        # Use 'is True' to avoid MagicMock truthiness in tests
        return getattr(cancellation, "is_cancelled", False) is True

    def _is_immediate_cancel(self) -> bool:
        """Check if immediate (force) cancellation has been requested."""
        if self._coordinator is None:
            return False
        cancellation = getattr(self._coordinator, "cancellation", None)
        if cancellation is None:
            return False
        # Use 'is True' to avoid MagicMock truthiness in tests
        return getattr(cancellation, "is_immediate", False) is True

    # ------------------------------------------------------------------
    # Error event helpers
    # ------------------------------------------------------------------

    async def _emit_error(self, message: str) -> None:
        """Emit agent:error event."""
        await self._hooks.emit(AGENT_ERROR, {"error": message})

    async def _emit_provider_error(self, error: LLMError) -> None:
        """Emit provider:error event with enriched LLMError data."""
        await self._hooks.emit(
            PROVIDER_ERROR,
            {
                "error": str(error),
                "retryable": error.retryable,
                "status_code": error.status_code,
                "provider": error.provider,
            },
        )

    async def _emit_session_end(self) -> None:
        """Emit agent:session_end with current state."""
        await self._hooks.emit(
            AGENT_SESSION_END,
            {"state": self._state_machine.state.value},
        )

    # ------------------------------------------------------------------
    # Steering (spec STEER-001 through STEER-010)
    # ------------------------------------------------------------------

    async def _drain_steering(self) -> None:
        """Drain pending steering messages into history.

        Each drained message becomes a SteeringTurn appended to history
        and an agent:steering_injected event is emitted.
        """
        messages = self._steering_queue.drain()
        for msg in messages:
            self._history.append(SteeringTurn(content=msg))
            await self._hooks.emit(AGENT_STEERING_INJECTED, {"content": msg})

    async def _process_follow_ups(self, last_result: str) -> str:
        """Process queued follow-up messages after the loop completes.

        Calls process_input() for each follow-up message. Emits
        SESSION_END only from the outermost call, after the entire
        follow-up queue is fully drained (spec Section 2.5).
        """
        result = last_result
        self._follow_up_depth += 1
        try:
            next_msg = self._follow_up_queue.drain()
            while next_msg is not None:
                result = await self.process_input(next_msg)
                next_msg = self._follow_up_queue.drain()
        finally:
            self._follow_up_depth -= 1

        # Emit SESSION_END only from the outermost follow-up call
        if self._follow_up_depth == 0:
            await self._emit_session_end()

        return result

    # ------------------------------------------------------------------
    # Loop detection (spec Section 2.10)
    # ------------------------------------------------------------------

    async def _check_loop_detection(self) -> None:
        """Check for repeating tool call patterns and inject warning.

        If loop detection is enabled and a pattern is detected, injects
        a warning as a SteeringTurn and emits an agent:loop_detection event.
        """
        if not self._config.enable_loop_detection:
            return
        warning = self._loop_detector.check()
        if warning is not None:
            self._history.append(SteeringTurn(content=warning))
            await self._hooks.emit(AGENT_LOOP_DETECTION, {"warning": warning})
            # Reset detector after firing to avoid repeated warnings
            self._loop_detector.reset()

    # ------------------------------------------------------------------
    # Context window awareness (spec Section 5.5)
    # ------------------------------------------------------------------

    async def _check_context_usage(self) -> None:
        """Estimate context usage and emit warning if over 80%.

        Uses the heuristic: 1 token ~ 4 characters.
        Informational only — no automatic compaction.
        """
        window_size = self._config.context_window_size
        if window_size <= 0:
            return  # Unknown or unlimited — skip check

        # Estimate total characters across all messages
        messages = self._convert_history_to_messages()
        total_chars = 0
        for msg in messages:
            if isinstance(msg.content, str):
                total_chars += len(msg.content)
            elif isinstance(msg.content, list):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        total_chars += len(block.text)
                    elif isinstance(block, ThinkingBlock):
                        total_chars += len(block.thinking)

        approx_tokens = total_chars / 4
        threshold = window_size * 0.8

        if approx_tokens > threshold:
            usage_percent = round(approx_tokens / window_size * 100)
            await self._hooks.emit(
                AGENT_CONTEXT_WARNING,
                {
                    "approx_tokens": int(approx_tokens),
                    "context_window_size": window_size,
                    "usage_percent": usage_percent,
                    "message": (
                        f"Context usage at ~{usage_percent}% "
                        f"of context window ({int(approx_tokens)}/{window_size} tokens)"
                    ),
                },
            )
