# Attractor Extensions

Documented divergences and additions relative to the canonical attractor nlspec at
[github.com/strongdm/attractor](https://github.com/strongdm/attractor). The current
canonical snapshot lives at `contracts/external/attractor-spec-canonical.md`.

**Role under the Converge layout (2026-09-02).** This file is the repo's
**decision-record store**: the place where a decided divergence from the external
contract is argued, evidenced, and dated. `ledger/rows.yaml`'s `DIVERGED` rows cite
entries here — a `DIVERGED` row without a decision record is a ledger that asserts a
decision nobody made. The extensions themselves are **not clauses of the external
contract** and therefore carry no ledger rows of their own; they are governed by this
file **pending promotion to an owned contract** (`contracts/engine-surface.v1`,
forthcoming). Until that contract exists, an extension's record lives here and nowhere
else. See `docs/VISION.md` for the compatibility doctrine that decides every disposition
below, and `ledger/rows.yaml`'s header for the extension rows removed from the ledger
when it was reshaped.

**All extensions are backward-compatible with the canonical spec — community `.dot` files
written against the canonical spec should continue to work without modification.**

When in doubt about whether a behavior is spec-conformant, consult the canonical snapshot
before assuming it is a bug.

An extension motivated by a recipe-shaped or other non-attractor consumer meets this
identical bar — see the Compatibility doctrine's rule 5 ("Anchoring survives scope") in
`docs/VISION.md`.

---

## Entry Format

Every entry below carries (or, for older entries, has been backfilled with) two mandatory
fields declared in the entry's banner blockquote (or immediately under the heading, for an
entry with no banner):

- **`depends-on: §NN`** (or `depends-on: none`) — the section number of any other entry in
  this file that the current one builds on. This file is a flat chronological list with no
  built-in dependency tracking; `depends-on` makes a stacked extension traceable to its base
  so a reader (or a future author) can see at a glance that entry N assumes entry M's
  behavior. An extension that depends on another entry which is itself an undecided or
  deferred divergence must say so here — don't let a later extension quietly stack on top of
  an open question for months without anyone noticing.
- **`upstream action:`** — **required whenever the entry's banner states the behavior
  DIVERGES from canonical spec** (not required for pure additions to spec-silent areas).
  The value must be one of:
  - a real link to the upstream PR or issue proposing the change at
    `strongdm/attractor` (e.g. `https://github.com/strongdm/attractor/pull/NN` or
    `.../issues/NN`), or
  - `deferred, reason: <one-line reason>, review-by: <YYYY-MM-DD>` — a concrete calendar
    date the deferral will be revisited, not a placeholder, or
  - `declining, reason: <one-line reason>` — an honest statement that no upstream filing
    is planned, because the evidence says one would not land (e.g. the upstream repo is
    dormant, has issues disabled, or its own open community PRs of this kind sit unmerged).
    Declining does not mean the divergence goes unrecorded: it stays exactly here, in this
    ledger, which is what actually informs consumers of this engine. Unlike `deferred`,
    `declining` carries no `review-by` date because there is no pending action to revisit
    on a calendar — only new upstream conditions (the repo becoming active again, issues
    reopening, a maintained fork appearing) would warrant reopening the entry.

  **A non-date value for `review-by` ("eventually", "TBD", "soon", "when we get to it") is
  not a permitted value.** Prose promising an upstream proposal with no date and no link is
  how a divergence sits unreviewed for months; a date makes it someone's job on a specific
  day. When a `review-by` date passes without the proposal being filed, the entry must be
  revisited: either file it, replace the date with a fresh one and a fresh reason, or — if
  the honest conclusion is that filing was never going to land — switch to `declining`.

An entry may additionally carry a **`status:` ABSORBED UPSTREAM @ `<sha>`** banner recording that
the canonical spec has since adopted that entry's behavior item-for-item — from that point the
cited canonical section is the normative text, `upstream action:` no longer applies (there is
nothing left to propose), and the entry body below the banner is retained verbatim purely for
numbering contiguity and history rather than as an independent specification.

---

## 1. BareValue Grammar Production

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §2.2 (attractor-spec-canonical.md:99, :106) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** The value grammar accepts unquoted bare identifiers in addition to quoted strings.
Examples: `shape=box`, `rankdir=LR`, `node_type=llm`. The grammar production is:

```
BareValue ::= [A-Za-z_][A-Za-z0-9_.:-]*
```

**Why:** Graphviz DOT source uses bare identifiers pervasively for built-in shape and
direction attributes. Requiring quotes everywhere would break existing community `.dot`
files. This is an additive clarification of what Graphviz already accepts; it is not a
departure from spec intent.

**Compatibility:** Fully backward-compatible. Quoted values continue to work unchanged.

---

## 2. `default_max_retries` (with Legacy Alias `default_max_retry`)

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §2.5 (attractor-spec-canonical.md:139) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** The graph-level retry ceiling attribute is `default_max_retries` (plural). The
singular `default_max_retry` is accepted as a legacy alias and maps to the same behavior.
Default value is `0` (no retries unless explicitly configured).

**Why:** The plural form is grammatically clearer ("the number of retries" rather than "the
maximum retry"). The legacy alias ensures any existing `.dot` files using the original
singular name continue to work without modification.

**Compatibility:** Both names are valid. Prefer `default_max_retries` in new pipelines.

---

## 3. `max_retries` Node Attribute Inherits Graph-Level Default

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §2.6 (attractor-spec-canonical.md:152) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** When a node omits the `max_retries` attribute, it inherits the graph's
`default_max_retries` value rather than defaulting to `0` independently. This allows a
single graph-level setting to establish a retry policy for all nodes simultaneously.

**Why:** Without inheritance, authors must repeat `max_retries=N` on every node that
should participate in a retry policy. The inheritance behavior is the natural complement to
`default_max_retries` existing at all: a graph-level default that nothing inherits would
serve no purpose.

**Compatibility:** Only observable in pipelines that set `default_max_retries` at the
graph level. Pipelines that do not set it see no change (effective retries remain 0).

---

## 4. `goal_gate` Accepts `PARTIAL_SUCCESS`

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §2.6 + §3.4 (attractor-spec-canonical.md:153, :466, :475) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** A node marked `goal_gate=true` is considered satisfied by either `SUCCESS` or
`PARTIAL_SUCCESS` outcome status. It is NOT satisfied by `FAIL`, `SKIP`, or other
statuses, and the pipeline exits with an unsatisfied-goal error if the node does not
reach at least `PARTIAL_SUCCESS`.

**Why:** Rigid `SUCCESS`-only gate semantics are too coarse for pipelines that implement
best-effort or iterative workflows — for example, a test-generation node that passes most
cases but flags a few as needing human review. Accepting `PARTIAL_SUCCESS` preserves the
gate intent (the node ran and made meaningful progress) while not blocking pipelines that
legitimately reach a partial outcome.

**Compatibility:** Existing `goal_gate=true` nodes that return `SUCCESS` are unaffected.
Nodes that return `PARTIAL_SUCCESS` now satisfy the gate where they previously would have
caused a pipeline failure.

---

## 5. Explicit TRANSFORM Phase in Execution Lifecycle

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §3.1 (attractor-spec-canonical.md:320-326) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** The execution lifecycle includes six phases rather than five:

```
PARSE -> TRANSFORM -> VALIDATE -> INITIALIZE -> EXECUTE -> FINALIZE
```

The TRANSFORM phase applies parse-time transforms (stylesheet resolution, variable
expansion, and custom AST transforms) before validation runs.

**Why:** Placing transforms before validation ensures that validation sees the final,
expanded graph — not the template form with unexpanded variables or unresolved stylesheets.
This prevents spurious validation failures on legal pipeline patterns that are valid only
after expansion.

**Compatibility:** Pipeline authors who consume the execution lifecycle events or hook into
the lifecycle will see a new `TRANSFORM` phase event before `VALIDATE`. Pipelines that do
not hook into lifecycle events are unaffected.

---

## 6. Error Semantics: `RETURN Outcome(status=FAIL)` vs `RAISE`

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §4.5 (attractor-spec-canonical.md:686-687; corroborated at §3.5 :502 and §3.2 :391-392) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** Handler error paths use `RETURN Outcome(status=FAIL, ...)` rather than raising
exceptions. Unhandled exceptions in handler code are caught and wrapped into a `FAIL`
outcome with the exception message in `notes`.

**Why:** Exception propagation from a handler would terminate the entire pipeline rather
than routing through the graph's conditional edges. Returning a `FAIL` outcome preserves
the pipeline's ability to dispatch to a failure branch (e.g., a `condition="outcome=fail"`
edge to a recovery node or human gate). This is the behavior authors expect: a failed node
should trigger failure-path routing, not crash the pipeline.

**Compatibility:** This is an implementation detail of the engine. Pipeline authors observe
`FAIL` outcomes on handler errors regardless of whether the internal mechanism uses
exceptions or return values. Existing pipelines are unaffected.

---

## 7. `type` vs `node_type` Internal Naming

> **status:** ABSORBED UPSTREAM @ `fb57a55` — canonical spec §2.6 (attractor-spec-canonical.md:166) now specifies this behavior. The canonical snapshot is the normative text; this entry is retained verbatim for numbering/history.

**What:** The externally visible DOT attribute name for the node handler type is `type`.
The engine may use an internal field named `node_type` to avoid reserved-word conflicts in
Python (where `type` is a built-in). Both names refer to the same concept; the external
behavior is identical.

**Why:** Python's `type` built-in creates naming conflicts in dataclasses and attribute
access. Using `node_type` internally avoids shadowing the built-in. The DOT attribute name
`type` remains canonical and externally visible.

**Compatibility:** Pipeline authors use `type=llm`, `type=parallel`, etc. in DOT source.
The internal renaming is invisible at the DOT level.

---

## 8. Per-Branch Session Isolation for Full-Fidelity Threading

**What:** Our implementation realizes the spec's §5.4 `full`-fidelity "reused session / same
thread" behavior via an internal `_session_pool` on the backend \u2014 an implementation construct
below the spec's `CodergenBackend` `run(node, prompt, context)` interface (the spec models no
session object). As of this change, when a node executes inside a **parallel branch**, its
session pool and completion-tracking state are **isolated per branch**: each branch runs on a
branch-scoped engine with a cloned backend. Concurrent branches no longer share session state.

**Why:** §3.8 mandates that "each parallel branch receives an isolated clone of the context."
Our `_session_pool` sits below the spec's abstraction, so the spec does not explicitly govern
it \u2014 but sharing it across concurrent branches violated the spec's isolation *intent* and our
own §4.12 handler-statelessness rule, producing silent non-deterministic cross-branch
contamination under `fidelity=full`. Per-branch isolation extends the spec's isolation intent
down to our session-pool layer.

**Compatibility:** Fully backward-compatible. Sequential pipelines and parallel pipelines
without nested stateful codegen see no change. No spec-conformant `.dot` file can depend on
cross-branch session sharing, because the spec never defines that behavior \u2014 it defines the
opposite (§3.8 isolation). This change moves observable behavior toward what a conforming
pipeline already assumes.

> **Implementation note:** `_session_pool` was superseded by `_thread_transcripts` (see §12–13); the per-branch isolation semantics described here remain in effect.

---

## 9. Same `thread_id` Across Concurrent Branches Resolves to Isolation

**What:** The spec contains an unresolved interaction: §5.4 thread-resolution says nodes
sharing a `thread_id` "reuse the same LLM session," while §3.8 says parallel branches must be
isolated. When the **same explicit `thread_id` appears on nodes in two different concurrent
parallel branches**, these two rules conflict. Our implementation resolves this by giving
**§3.8 (branch isolation) precedence**: each branch's nodes get an isolated session even if
they carry an identical `thread_id` to a sibling branch's nodes. Thread-id-based session reuse
continues to work normally for the **sequential** case (nodes in the same linear path).

**Why:** §3.8's isolation mandate is the stronger, more consistent guarantee; a shared LLM
session across concurrent branches is precisely the contamination this change eliminates.
"Isolate by default" is the safe, deterministic resolution of a spec self-contradiction.

**Compatibility:** Backward-compatible for all spec-conformant pipelines except the narrow,
spec-self-contradictory case of an author deliberately placing the same `thread_id` on nodes
in different concurrent branches expecting them to share one session \u2014 a behavior the spec
never coherently defines. Such a pipeline relies on undefined/contradictory behavior; we make
the resolution explicit and deterministic here.

---

## 10. `shape=folder` / `dot_file=` Sub-Pipeline Nodes

**What:** We support a sub-pipeline node declared via `shape=folder` with a `dot_file=`
attribute, which runs an entire child `.dot` graph as a single node's execution. The spec
describes sub-pipeline composition as a *pattern* (§9.4 \u2014 "a node whose handler runs an entire
sub-graph as its execution," with the manager loop named as the example) but does not define a
dedicated `shape=folder` shape or `dot_file=` attribute for it.

**Why:** A first-class folder/sub-pipeline node is ergonomic for composing pipelines from
reusable `.dot` fragments without the manager-loop supervisor machinery. It implements the
spec's §9.4 sub-pipeline pattern with a dedicated, declarative shape.

**Compatibility:** Additive and non-shadowing. `folder` is not a spec-assigned shape in the
§2.8 shape\u2192handler table, and `dot_file` does not collide with any spec-defined attribute
name, so the mechanism cannot change the behavior of any spec-conformant `.dot` file.
(Documenting a pre-existing extension that was previously undocumented.)

**`dot_file=` path resolution:** A relative `dot_file=` value is resolved by
`resolve_dot_path()` (`handlers/pipeline.py`) against a **precedence chain**, not a search
path -- the first non-empty candidate wins, with no existence check:

1. **Absolute path** -- used as-is.
2. **`graph.source_dir`** -- the directory of the `.dot` file that produced the *current*
   graph (root or child).
3. **`context.target_dir`** -- the pipeline's working directory (`--cwd` on the standalone
   CLI; the mounted orchestrator has no equivalent and skips this tier).
4. **`os.getcwd()`** -- the process's current working directory, as a last resort.

Every **child** graph reached through a `shape=folder` node already gets its `source_dir`
set to its own `.dot` file's directory (`PipelineHandler.execute()`, step 5), so a
grandchild's relative `dot_file=` resolves beside the child regardless of where the root
came from. A **root** graph gets its `source_dir` seeded from the directory of the `.dot`
file passed to the entry point that invoked it -- the standalone CLI (`attractor run
<file>`), the mounted `PipelineOrchestrator` (a local `dot_file` in its config), and the
`run_pipeline` tool (a `dot_file` input, forwarded to the mounted orchestrator's spawned
child session as an explicit `source_dir` alongside the already-resolved DOT text) all seed
it this way. Only an **inline** DOT source (`--dot-source`, a `dot_source` config value, or
a `dot_source` tool input) has no backing file and therefore no directory to seed --
`source_dir` stays empty for that root.

**`context.target_dir` (`--cwd`) is an independent knob and does not shadow `source_dir`.**
It answers a different question -- where box/tool nodes write files and read relative
inputs at *runtime* -- while `source_dir` answers where the pipeline's own `.dot` tree lives
on disk. The precedence chain above means an explicitly-set `graph.source_dir` always wins
over `context.target_dir` for `dot_file=` resolution: pointing `--cwd` at a separate
workspace does not require flattening a multi-file pipeline into that workspace.

*Addendum (2026-08-18, issue #200): an unresolvable child `dot_file=` is now its own
**terminal failure class at NODE ENTRY**, and the resolution diagnostic names **every** tier
of the chain above -- not only the tier that won.*

**What did not change (the load-bearing part).** Resolution stays **LAZY**. There is still no
existence check in `resolve_dot_path()`, and still none in `validate()` /
`validate_or_raise()`: a `dot_file=` target that does not exist at parse or admission time is
a **supported shape**. That laziness is what makes **write-then-run composition** possible --
a node writes a child `.dot` during the run and a later `shape=folder` node executes it --
which `examples/objective/objective-runner.dot`'s `compose` path does today
(`docs/designs/2026-08-15-objective-layer.md` §2 P1 / §2.6 finding F2). An admission-time
existence gate would make that graph, and any composition layer, unable to start at all. It
was considered and deliberately **rejected**.

**What changed.** The old behaviour returned `Outcome(FAIL, "Child DOT file not found: X")`
from `PipelineHandler.execute()` step 3. A FAIL outcome goes to edge selection, where FAIL is
fail-fast (§16, no plain-edge drift), so a parent graph with no failure edge terminated
through the §33 no-matching-edge hard fail:

```
[PIPELINE] ✗ Error at child (no_matching_edge): Child DOT file not found: /tmp/…/missing-child.dot
attractor: notes:
No matching edge from node 'child'
```

That framing named the wrong subsystem -- there was no routing problem -- and printed only
the single chosen path, so "resolved against the wrong base directory" had to be inferred.

The handler now asserts existence at **node entry** and raises `ChildDotResolutionError`
(`handlers/pipeline.py`), a distinct class carrying the node id, the literal `dot_file=`
value (plus its `$variable`-expanded form when they differ), and each of the four tiers above
with its would-be path, whether that path exists, and whether it was chosen or skipped
because an earlier tier won. When a lower-precedence tier *does* hold the file, the message
says so outright. `execute_with_retry()` re-raises it rather than flattening it into a FAIL
outcome (retrying cannot create the file); `PipelineEngine.run()` catches it before Step 5
and terminates with `error_type="child_dot_resolution"`, and `run_subgraph()` preserves the
same diagnostic verbatim for folder nodes reached through a parallel branch or the
manager-loop in-graph path.

**Deliberately terminal.** There is no child graph to run and no honest way to route around
one that does not exist, so this fault does not participate in §3.7 per-node failure routing.
Folder-node failure routing itself is untouched: a child that *runs* and fails still
propagates FAIL verbatim and still takes an `outcome=fail` edge or a `retry_target`
(`test_folder_node_failure_routing.py`). Only the "there is no child" case is terminal.

**Advisory lint sibling.** `attractor lint` gained **TOPO-010** (`WARNING`, lint-only) for a
*static relative* `dot_file=` target absent at lint time -- see §32's catalog. It is advisory
because the linter cannot distinguish an author's typo from a child an upstream node writes
mid-run, and it skips absolute targets, `$variable` targets, and graphs with no `source_dir`.
It never fails the exit code and never blocks a composition graph.

**Known residual (named, not silently absorbed):** the manager-loop child dotfile path
(`handlers/manager_loop.py`, `shape=house` / `stack.manager_loop`, marked experimental in the
shape table) still returns `Outcome(FAIL, "Child DOT file not found: …")` and is unchanged
here. It shares `resolve_dot_path()` but not the folder node's execution branch or its
routing semantics; converting it is a separate behaviour change with its own compat surface,
and issue #200's repro does not cover it.

---

## 11. Sub-Pipeline and Manager-Child Execution Is a Fresh Session Boundary

**What:** Same-`thread_id` LLM session continuity (§5.4 thread resolution) applies WITHIN a
single graph traversal. It does NOT cross a sub-pipeline boundary: a node inside a
`shape=folder` / `dot_file=` sub-pipeline (§9.4) or a manager-loop child dotfile (§4.11) runs
as a separate child graph/engine and starts a fresh LLM session, even if it carries the same
`thread_id` as a node in the parent graph. Session continuity for a shared `thread_id` holds
for inline nodes and flattened DOT `subgraph cluster_*` blocks (which §11.1 flattens into the
same graph), but not across a child-graph execution boundary.

**Why:** The spec frames sessions as run-local and non-serializable (§5.3: "in-memory LLM
sessions cannot be serialized"; §3.1 finalize closes sessions), the thread-resolution ladder
is graph-scoped (§5.4, tier 3 is "graph-level default thread"), and §9.4 defines a
sub-pipeline as "a node whose handler runs an entire sub-graph as its execution" — a separate
execution unit. This matches the subagent model (coding-agent-loop §7.1: a child session "runs
its own agentic loop with its own conversation history but shares the parent's execution
environment"). Our implementation makes this concrete: a sub-pipeline / manager child runs on
a child engine with its own session pool. The spec does not explicitly state cross-sub-pipeline
continuity either way; we adopt "fresh boundary" as the deterministic, spec-intent-aligned
choice, consistent with the per-branch isolation decisions in sections 8 and 9.

**Compatibility:** Backward-compatible. No spec-conformant `.dot` can depend on
cross-sub-pipeline session continuity, because the spec never promises it and the surrounding
normative clauses (§5.3, §5.4, §9.4) indicate the opposite. Authors who need a node to continue
a shared-`thread_id` session must keep it inline in the same graph (or in a flattened cluster),
not behind a sub-pipeline / folder / manager-child boundary.

---

## 12. `fidelity=full` Continuity Is Realized via `parent_messages` at Node-Exchange Granularity

**What:** The spec's §5.4 `full`-fidelity "reuse the same session / full history preserved"
requirement is realized in our implementation by a backend-held message-list carrier injected
into each subsequent same-thread spawn via the `parent_messages` mechanism (foundation
`_prepared.py` §4.5 leave-open). The carrier holds **node-exchange granularity**: one
`(role=user, content=instruction)` + `(role=assistant, content=final_output)` pair per `full`
node. The child agent's inner tool-loop turns are **not** included — only the conversation
*between* nodes is preserved, not the child's internal reasoning.

*Addendum (2026-08-28, support#498): the "one pair per `full` node" claim above needs
qualification — as originally implemented it held only when the node's `final_output` was
non-empty. Before this addendum, a node whose child ended on a terminal tool call with no
trailing prose (the normal "work → report_outcome → end" turn shape) caused BOTH halves of the
pair to be silently dropped, even when a recoverable outcome existed — erasing that node's
exchange from every later same-thread spawn's `parent_messages`. The corrected rule: the pair is
**always** emitted when the turn produced a recoverable outcome, whether or not `final_output`
is empty. When it is empty, the assistant half is instead a synthesized marker — attributed
tool-event content, never invented prose — naming the terminal verdict the child ended on, in
one of two shapes keyed on §25's `is_explicit` flag: `[report_outcome: ...]` when a real
`report_outcome` call (or other explicit verdict source) produced the outcome, or
`[spawn-completion: ...]` when the outcome was instead inferred from the orchestrator's own
completion status with no `report_outcome` call at all — the `report_outcome` prefix is reserved
for the former so the transcript never asserts a tool call that did not happen. Whether a
recoverable outcome exists, and which of the two shapes it takes, is governed entirely by §35's
Precedence Policy and §25's `is_explicit` contract; this entry does not redefine either.*

**Why:** The spec's §5.4 language ("reuse the same LLM session", "full history preserved") is
written as a *behavior specification*, not a mechanism mandate. The spec separately notes
(§5.3) that sessions are in-memory and non-serializable, and unified-llm §2.6 models the LLM
client as stateless (continuity = caller-passed message list). Our realization of §5.4 using
`parent_messages` is mechanism-not-policy: the spec's §4.5 CodergenBackend interface is
silent on how continuity is achieved, leaving this to the app layer. Node-exchange granularity
(instruction + final output) was accepted as the meaning of `full` at the backend layer — the
spawn result exposes only `output` + `session_id`, not inner tool-loop turns, so inner-turn
fidelity across nodes is architecturally inaccessible at this layer.

**Compatibility:** Additive and non-breaking. Prior behavior (sub_session_id re-pass) was
silently broken — it never preserved history because session_id is an identity/trace token,
not a history pointer. This change restores the spec-mandated behavior. No spec-conformant
`.dot` file can depend on the broken non-continuity.

---

## 13. `thread_id` Is Branch-Local — Same `thread_id` in Sibling Branches Does Not Join Conversations

**What:** `fidelity=full` session continuity (§5.4 thread resolution) is *branch-local*: the
backend's `_thread_transcripts` carrier is reset to `{}` when a backend is cloned for a
parallel branch (`clone()`). Two sibling branches that both carry an explicit `thread_id`
**do not share conversation history** — each branch accumulates its own independent
transcript. Thread-id-based history continuity operates only within a single linear path
(i.e., a single branch's sequential execution).

**Why:** This resolves the same §5.4 vs §3.8 spec conflict addressed in §9 (per-branch
session-pool isolation): §3.8 isolation (each parallel branch receives an independent clone)
takes precedence over §5.4 thread-id-based reuse when the two rules conflict. Isolation is
the deterministic, safe resolution — a shared conversation across concurrent branches is
precisely the cross-contamination the per-branch isolation design eliminates. The transcript
isolation is a natural consequence of the backend clone resetting mutable state.

**Compatibility:** Backward-compatible. The prior implementation was broken for cross-node
continuity regardless of branching, so no existing pipeline could have been relying on
cross-branch conversation sharing. Authors who intend a shared thread to carry history across
nodes must place those nodes in the same sequential path (not in sibling parallel branches).

---

## 14. `allow_partial` Applies on Node Timeout, Not Only Retry Exhaustion

**What:** The canonical spec scopes `allow_partial` (§2.6) to a single trigger: "Accept
PARTIAL_SUCCESS when retries are exhausted instead of failing" (§5.2 retry pseudocode). We
extend it to a second trigger: when a node with `allow_partial` set exceeds its `timeout`
(§2.6), the engine yields `PARTIAL_SUCCESS` instead of `FAIL`. Because `PARTIAL_SUCCESS` is
success-class for routing (§5.2), the graph continues along the timed-out node's unconditional
edge rather than terminating the run. Without `allow_partial`, a timeout still produces `FAIL`
and flows through normal failure routing (§3.7) — unchanged.

**Why:** For iterative loops (a node meant to make incremental progress across many
executions, with progress recorded in context/files), a single slow iteration hitting its
timeout would otherwise tear down the entire run via §3.7 termination. `allow_partial` is the
author's explicit opt-in that an incomplete-but-progressing node is "good enough to proceed" —
the same intent the spec already honors for retry exhaustion and that §4 honors for goal gates.
Applying it on the timeout path extends that intent to the one other place a node can fail to
fully complete. The behavior is gated entirely behind the opt-in attribute; nodes without it
see no change.

**Note on attribute spelling:** This extension also corrects a string-vs-bool defect at the
`allow_partial` call sites. The DOT parser coerces *unquoted* `allow_partial=true` to bool
`True` but leaves *quoted* `allow_partial="true"` as the string `"true"`; the call sites
previously tested `attrs.get("allow_partial") is True`, which never matched the quoted form —
so `allow_partial` was inert for the common quoted spelling on both the retry-exhaustion and
timeout paths. Both call sites now accept bool `True` or the string `"true"`, so both DOT
spellings behave identically (consistent with extension §1, BareValue, where quoted and
unquoted values are equivalent).

**Compatibility:** Fully backward-compatible. Nodes without `allow_partial` are unaffected
(timeout still routes via §3.7). Nodes that set it now continue past a timeout where they
previously terminated the run — moving observable behavior toward the author's stated intent.
No spec-conformant `.dot` file can depend on the prior "single timeout kills the graph despite
`allow_partial`" behavior, since that was the defect this corrects.

---

## 15. `max_pipeline_duration` Graph-Level Wall-Clock Timeout

**What:** A graph-level attribute `max_pipeline_duration` (integer, milliseconds) that is NOT
defined in the upstream attractor nlspec. When set, the engine checks elapsed wall-clock time
before each step, AND bounds each node's own execution by whatever budget remains; if the
elapsed time exceeds `max_pipeline_duration` (between steps) or the remaining budget is
exhausted DURING a node's own execution, the pipeline terminates immediately with `status=FAIL`
and `failure_reason="max_pipeline_duration_exceeded"`.

**Why:** The upstream spec's step-count ceiling (`max_steps`) guards against infinite loops but
does not bound wall-clock time. Long-running nodes (network calls, LLM invocations) can stall
a pipeline for an unbounded duration even within the step ceiling. `max_pipeline_duration`
provides an independent wall-clock safety bound that is orthogonal to step count and useful
for production deployments with SLA requirements.

**Update (2026-08-31, attractor-674 -- node-granularity enforcement):** the check described
below as "before each step" is real but was, before this update, the ONLY enforcement point --
a single node that itself ran unbounded (network hang, spawned-agent stall) could sail straight
past the ceiling with nothing but an EXTERNAL hard kill (e.g. a CI job's own `timeout-minutes`)
to stop it, leaving `checkpoint.json` at `run_state: in_flight` with no honest classification.
Live evidence: run 33337401367 (2026-08-30) sat 89 minutes inside one author node past a 19800s
fuse; only the CI job's `timeout-minutes: 360` eventually killed it, 20+ minutes over its own
ceiling. The engine now ALSO bounds the node's own await by the REMAINING budget at node start
(computed once, at dispatch time -- not re-checked continuously inside the node), so the fuse is
enforced at node granularity, not just between nodes. This is a behavior-surface update to this
same extension, not a new one: the attribute, its name, its milliseconds unit, its
`failure_reason`/message, and the between-step check are all unchanged.

**Behavior:**
- Checked before each step in the main execution loop (Step 0 in the engine's step dispatch) --
  unchanged.
- ALSO bounds the node's own handler execution: at node dispatch, the engine computes the
  remaining budget (`max_pipeline_duration` minus elapsed-so-far) and awaits the node bounded by
  `min(remaining_fuse_budget, node's own timeout=)` when both apply -- the tighter of the two
  governs the await, and its identity governs which outcome fires on expiry (the graph-level
  fuse always wins a tie, since its whole-pipeline termination must never be masked as an
  ordinary per-node `timeout=` the graph could route around).
- On mid-node expiry: the node's task is cancelled, with a bounded grace window
  (`PipelineEngine._FUSE_CANCEL_GRACE_S`, 5s) for its own cancellation cleanup to finish before
  the engine gives up waiting on it and proceeds -- the engine's own forward progress is never
  held hostage to a handler that does not cooperate promptly with cancellation. The interrupted
  node's `status.json` is written HONESTLY (FAIL, same `failure_reason`), but the node is
  deliberately NOT added to `completed_nodes` -- it never finished, so a resume of an earlier
  checkpoint would (correctly) re-execute it fresh. No new checkpoint is written for the
  interrupted node; the on-disk checkpoint already reflects the last node that genuinely
  completed, and `run()`/`resume()` unconditionally flip its `run_state` to `completed` once this
  path's Outcome returns -- never left `in_flight` even though the ENGINE (not an external killer)
  is what noticed the ceiling.
- Measured via `time.monotonic()` (elapsed milliseconds since pipeline start).
- Terminates the pipeline without executing the current step if the limit is exceeded (between
  steps), or without waiting for the current step to finish (mid-node).
- The termination outcome carries `failure_reason="max_pipeline_duration_exceeded"` and a
  human-readable `notes` message showing the configured limit -- IDENTICAL text at both the
  between-step and mid-node call sites (external consumers, including this repo's own lane
  workflow classify steps, grep the literal substring "exceeded max duration").
- **Decision (scope, stated not silently expanded):** mid-node fuse termination exits directly,
  exactly like the pre-existing between-step path -- it does NOT route through any
  recovery/postmortem machinery. The known gap ("fuse exit bypasses the recover wall") is
  unchanged by this update.

**Implementation locations:**
- `engine.py` -- `_run_loop`'s Step 0 (between-step check, unchanged) and Step 2 node dispatch
  (node-granularity bounding, new); `PipelineEngine._await_node_bounded` (bounded-grace
  cancellation helper); `PipelineEngine._terminate_fuse_mid_node` (mid-node termination path)
- `graph.py` -- `max_pipeline_duration: int | None` field on the `Graph` model (milliseconds,
  unchanged)
- `dot_parser.py` -- promotes the DOT graph-block attribute to `graph_fields`, coercing to `int`
  (unchanged)
- Tests: `modules/loop-pipeline/tests/test_fuse_node_granularity.py` (RED-proofed: hangs/overruns
  on the pre-fix engine, terminates near budget on the fix)

*Addendum (2026-09-06, issue #34): what a cancelled TOOL node actually leaves behind.* The
mid-node bullet above says the node's task is cancelled and given a bounded grace window "for its
own cancellation cleanup" -- that presumed each handler HAD such cleanup. `ToolHandler` did not.
It killed its `create_subprocess_shell` child on exactly one path (its OWN internal
`asyncio.TimeoutError` from the node's `timeout=`), and `asyncio.CancelledError` is a
`BaseException`, so the handler's `except Exception` never saw an external cancellation either:
the `CancelledError` propagated correctly while the OS child kept running, orphaned from the
engine's bookkeeping. The gap PRE-DATES this fuse update (a node with its own `timeout=` could
already reach it), but node-granularity enforcement made it reachable by EVERY tool node in any
pipeline that sets `max_pipeline_duration`, not just nodes that opt into their own `timeout=`.
`ToolHandler.execute()` now kills and reaps its child (`proc.kill()` + a bounded `proc.wait()`,
`ProcessLookupError`-guarded for the already-exited race) from ONE `finally`-invoked routine,
`handlers/tool.py::_kill_and_reap`, covering every exit path -- normal completion (a no-op, the
child already has a returncode), the node's own `timeout=`, external cancellation, and any other
post-spawn exception. Its own wait is bounded (`_REAP_TIMEOUT_S`, 3s) so it can never hold the
engine's `_FUSE_CANCEL_GRACE_S` (5s) window open indefinitely. No outcome, message, or
`failure_reason` changes at either fuse call site; the only observable change is that the OS
child is gone. Tests: `modules/loop-pipeline/tests/test_tool_subprocess_reap.py` (RED-proofed:
the sleeper survives cancellation on the pre-fix handler, both at the handler seam and
end-to-end through this entry's own fuse path).

**Compatibility:** Additive. Pipelines that do not set `max_pipeline_duration` are unaffected
(the attribute defaults to `None` and both checks are skipped). The attribute name does not
collide with any upstream spec-defined graph attribute. A pipeline that previously relied on a
single node running past `max_pipeline_duration` without being cut off (i.e. depended on the
pre-fix gap) is, by definition, the incident this update closes -- there is no conformant reason
to depend on that gap.

---

## 16. Fail-Fast Edge Routing with `runs_on` / `continue_on_fail`

**What:** On a node `FAIL` outcome, unconditional out-edges are followed only if the target
node declares `runs_on` ∈ {`always`, `failure`}; otherwise routing stops (fail-fast). The
`continue_on_fail` attribute opts a node out of fail-fast propagation. Canonical §3.3 step 4
selects the highest-weight unconditional edge regardless of outcome status.

**Why:** Fail-fast prevents a failed stage from silently feeding garbage into downstream work.
Cleanup/notification nodes can still run via `runs_on=always|failure`. This is the engine's
"fail loud, don't proceed in a lesser state" stance.

**Compatibility:** Pipelines with no failures behave identically to canonical. Pipelines that
relied on canonical "continue past FAIL on the best unconditional edge" must add
`runs_on=always` (or `continue_on_fail`) to the intended successor.

**Spec-intended alternative (teach this first for new pipelines):** canonical §3.7 Failure
Routing already gives a graph-native way to route around a FAIL without `runs_on=` /
`continue_on_fail=`: add an explicit edge with `condition="outcome=fail"` from the node that may
fail to the desired successor (canonical §3.7 rule 1, "Fail edge" — checked before this
engine's fail-fast gate ever applies). Worked example, no `runs_on=` attribute anywhere:

```dot
build   [shape=box, prompt="..."]
cleanup [shape=box, prompt="Clean up partial build artifacts."]
deploy  [shape=box, prompt="Deploy the build."]

build -> cleanup [condition="outcome=fail", label="fail-fast: explicit route"]
build -> deploy  [label="success: continue"]
```

If `build` fails, the `condition="outcome=fail"` edge is what `select_edge()` matches; if
`build` has no such edge and no `retry_target`/`fallback_retry_target`, the pipeline terminates
on the failure (canonical §3.7 rule 4) — the same fail-fast guarantee `runs_on=`/
`continue_on_fail=` exists to provide, expressed with zero DOT-runner-specific vocabulary.
`runs_on=`/`continue_on_fail=` remains the right tool when a node must run regardless of
*which* upstream node failed (one cleanup/notification node fed by several possible
predecessors) — the explicit-edge pattern above needs one edge per predecessor;
`runs_on=always` needs none.

> **Disposition note (dated 2026-08-29, maintainer ruling, Lane F extensions-undo audit —
> DEMOTE):** Usage census (four repos, `.dot` files only): **amplifier-bundle-dot-runner** —
> 1 test fixture (`modules/loop-pipeline/tests/fixtures/parent_with_child.dot`), 12 test files
> incl. dedicated `test_runs_on_axis.py` / `test_p8_continue_on_fail.py`, zero shipped/example
> graphs. **amplifier-bundle-attractor** — zero occurrences in any shipped graph under
> `examples/**` or `.github/capsule-pipeline/**`; its "recover wall" fail-class routing is built
> on explicit `condition="outcome=..."`/`context.tool.last_line=...` edges, not this attribute.
> **amplifier-resolver-dot-graph** — real, heavy production usage: 48 occurrences across 8
> shipped pipelines (`pipelines/implement.dot`, `pipelines/expert_builder.dot`,
> `pipelines/experiments/reality_report.dot`, `pipelines/resolve_validated.dot`,
> `pipelines/subgraphs/goal_convergence_core.dot`, `pipelines/pr_feedback.dot`,
> `pipelines/wip/reality_check_explore.dot`, `pipelines/goal.dot`), plus engine-level reads in
> `handlers/reality_check_invoke.py` and `handlers/harvest.py`. **amplifier-resolve** — zero.
> Real downstream production reliance means the spec alternative does not *fully* serve — an
> evidence-based full BACK-OUT is not supported here. Disposition: **DEMOTE, not BACK-OUT.** No
> code change; conformance-matrix row `ATX-M-016` (`DIVERGE-DECIDED`) is unaffected. This
> entry's teaching order flips so the canonical §3.7 explicit-edge pattern is what a new
> pipeline author reaches for first; `runs_on=`/`continue_on_fail=` is retained, documented
> second, as the shared-target escape hatch resolver-dot-graph's shipped pipelines depend on.

> **Status update (2026-08-30, maintainer ruling, branch `feat/extensions-rip-3` --
> supersedes the 2026-08-29 DEMOTE above): status: REMOVED.** "Rip those band-aids off
> now too." `runs_on=`/`continue_on_fail=` are DELETED -- `edge_selection.py`'s
> `_target_runs_on()` fail-fast gate and `engine.py`'s `_get_runs_on()`/continue_on_fail
> override are gone, not merely de-emphasized. One-line migration: replace with an
> explicit `condition="outcome=fail"` edge (canonical Sec3.7). This repo's own one
> fixture (`tests/fixtures/parent_with_child.dot`) is migrated in-branch; its 12 test
> files are deleted with the mechanism. `attractor lint` gains ATTR-LINT-001 (ERROR,
> one release) naming the migration pattern when either attribute is still declared.
> See `MIGRATION.md`.

## 17. Node I/O Contracts: `requires=` / `outputs=` with Skip Propagation

**What:** Nodes may declare `requires=<keys>` and `outputs=<keys>`. A node whose required
inputs are absent (e.g. produced by a skipped/failed upstream node) is itself skipped, emitting
`PIPELINE_NODE_SKIPPED`; a node that completes without producing its declared `outputs` emits
`PIPELINE_NODE_CONTRACT_VIOLATION`. Skips propagate along the dependency chain.

**Why:** Makes data dependencies explicit and turns "ran but produced nothing useful" into a
loud, observable event rather than a silent downstream failure.

**Compatibility:** Additive — nodes that declare neither attribute are unaffected.

**Spec-intended alternative (teach this first for new pipelines):** the same two effects —
skip a node whose inputs never materialized, and surface a node that produced nothing useful —
are reachable with vocabulary the canonical spec already defines: `condition=` clauses over
`context.<key>` (§10.4/10.5) for the "did the upstream data show up" half, and a `shape=tool`
node running a file-existence check for the "did this node's artifact actually land" half.
Worked example, no `requires=`/`outputs=` anywhere:

```dot
extract [shape=box, prompt="Extract the customer record to context key extracted_record."]

check_extracted [shape=tool, tool_command="test -f .ai/extracted_record.json && echo present || echo absent"]

extract -> check_extracted
check_extracted -> summarize [condition="context.tool.last_line=present", label="input landed"]
check_extracted -> skip_note [condition="context.tool.last_line=absent", label="input missing -- explicit skip"]
```

`context.<key>` conditions cover the "requires=" half directly (route only when the expected
context key is actually set); the tool-node file-existence probe above covers the "outputs="
half for a node whose contract is a file artifact rather than a context key. Both compose with
ordinary `condition=` routing, so the skip is visible in the graph itself rather than inferred
from an internal `PIPELINE_NODE_SKIPPED` event.

> **Disposition note (dated 2026-08-29, maintainer ruling, Lane F extensions-undo audit —
> DEMOTE):** Usage census (four repos, `.dot` files only): **amplifier-bundle-dot-runner** —
> zero shipped/example graphs; engine-internal coverage only (`test_outputs_attribute.py`,
> `test_engine_bug_h_requires_attribute.py`, `test_contract_violation_event.py`,
> `test_parallel_ignore_does_not_populate_failed_outputs.py`). **amplifier-bundle-attractor** —
> zero occurrences in any shipped graph under `examples/**` or `.github/capsule-pipeline/**`.
> **amplifier-resolver-dot-graph** — real, heavy production usage: 27 occurrences across 12
> shipped pipelines (`pipelines/implement.dot`, `pipelines/expert_builder.dot`,
> `pipelines/dtu_validate_wrap.dot`, `pipelines/dotpowers.dot`, `pipelines/resolve_validated.dot`,
> `pipelines/subgraphs/deliver_human_decides.dot`, `pipelines/subgraphs/security_review.dot`,
> `pipelines/subgraphs/goal_convergence_core.dot`, `pipelines/subgraphs/dtu_validate.dot`,
> `pipelines/develop.dot`, `pipelines/dev_machine.dot`, `pipelines/goal.dot`).
> **amplifier-resolve** — zero. This is NOT the clean zero-usage BACK-OUT candidate the initial
> ruling expected — the evidence contradicts that expectation, and the ruling's own method
> ("follow the evidence") governs. Disposition: **DEMOTE, not BACK-OUT.** No code change. This
> entry's teaching order flips so the canonical-vocabulary `condition=context.<key>` /
> file-existence-probe pattern is what a new pipeline author reaches for first;
> `requires=`/`outputs=` is retained, documented second, for pipelines already declaring it
> (12 shipped resolver-dot-graph pipelines, including its own `goal.dot` and `dev_machine.dot`
> entry points).

> **Status update (2026-08-30, maintainer ruling, branch `feat/extensions-rip-3` --
> supersedes the 2026-08-29 DEMOTE above): status: REMOVED.** `requires=`/`outputs=`
> are DELETED: the Bug H pre-execution file-validation backstop (`engine.py
> ::_check_requires`) and the explicit `outputs=` parser (`node_outputs.py`) are gone.
> One-line migration: `condition=context.<key>` plus a `shape=tool` file-existence
> probe (canonical vocabulary only). This repo's engine-internal test files
> (`test_outputs_attribute.py`, `test_engine_bug_h_requires_attribute.py`,
> `test_contract_violation_event.py`,
> `test_parallel_ignore_does_not_populate_failed_outputs.py`) are deleted with the
> mechanism. `attractor lint` gains ATTR-LINT-001 (ERROR, one release) for either
> attribute. The handler-INFERRED output table (tool/parallel skip-propagation) is
> unaffected -- only the two EXPLICIT DOT attributes are removed. See `MIGRATION.md`.

## 18. Parallel Join Policies Beyond Canonical: `k_of_n` / `quorum` / `error_policy`

**What:** `shape=parallel` fan-out supports join policies beyond canonical `wait_all` /
`first_success`: `k_of_n` (proceed when k branches succeed), `quorum`, and a configurable
`error_policy` governing how branch errors affect the join.

**Why:** Real fan-out workloads need partial-completion semantics (e.g. "best 3 of 5 drafts")
without hand-rolling them in conditions.

**Compatibility:** Additive — default join behavior matches canonical `wait_all`.

> **Note (usage check, 2026-08-14):** upstream **removed** all three of these from the spec at
> `fb57a55` — canonical §4.8's join-policy table now lists only `wait_all` and `first_success`
> (`specs/canonical/attractor-spec-canonical.md:848-851`) and the error-policy table is gone
> entirely; `k_of_n`, `quorum`, and `error_policy` appear nowhere in the canonical snapshot. They
> are therefore pure extensions now rather than a superset of a canonical vocabulary. Shipped-graph
> usage across every `.dot` in this repo (`examples/**`, `.github/capsule-pipeline/**`, module and
> e2e fixtures): **`k_of_n` = 0, `quorum` = 0, `error_policy` = 5** (`examples/pipelines/05-parallel-fan-out.dot:33`,
> `examples/pipelines/10-full-attractor.dot:65`, `examples/pipelines/practical/pr-review.dot:29`,
> `examples/pipelines/practical/feature-build.dot:35`, `examples/pipelines/practical/multi-lens-review.dot:41`).
> `k_of_n` and `quorum` are a **subtraction candidate — no shipped graph uses them**; `error_policy`
> is genuinely in use and is not. No code was removed here; this note records the finding only.

### status: REMOVED (`k_of_n`/`quorum` only) (2026-08-31, maintainer ruling, Lane 1b -- `feat/extensions-walkback-2`)

**Ruling:** the 2026-08-14 usage-check note above already identified `k_of_n`/`quorum` as a clean
subtraction candidate and recorded the finding without acting on it. Continuing this repair
effort's posture (same principle as Sec 23's and Sec 35's REMOVED notes): once a mechanism is a
confirmed zero-usage subtraction candidate, act on the finding instead of re-recording it.
`error_policy` (`fail_fast`/`continue`/`ignore`) is untouched -- it is load-bearing (2026-08-14
found 5 shipped-graph uses; this pass's fresh census below re-confirms real, non-zero usage in
consumer repos too).

**Re-confirmed zero usage (four repos, `.dot` files):** fresh shallow clones of
amplifier-bundle-attractor, amplifier-resolver-dot-graph, and amplifier-resolve, plus this
repo's own tree -- **`k_of_n` = 0, `quorum` = 0** everywhere, unchanged from the 2026-08-14
finding. `error_policy` remains genuinely in use (non-zero hits in amplifier-bundle-attractor's
shipped graphs, consistent with the original 5-use finding in this repo).

**What actually changed:** `handlers/parallel.py`: the `_run_k_of_n()` early-exit runner, the
`join_policy == "k_of_n"` dispatch branch in `ParallelHandler.execute()`, and the `k_of_n`/
`quorum` branches of `_apply_join_policy()` (including the now-unused `math` import) are
deleted. A node declaring `join_policy=k_of_n` or `join_policy=quorum` now falls through to
`_apply_join_policy()`'s existing "unknown policy" branch -- the SAME `wait_all`-equivalent
fallback any other unrecognized `join_policy` value already received; this is not a new
behavior, just the pre-existing fallback claiming two more (unused) input values. `min_success`/
`quorum_fraction` are no longer read anywhere and are ordinary unrecognized node attributes now.
Tests deleted with the behavior: `TestKOfNJoinPolicy`, `TestQuorumJoinPolicy`, and the four
k_of_n/quorum cases in `TestPolicyEdgeCases` (`tests/test_parallel_policies.py`);
`TestKOfNEarlyExit` in full (`tests/test_parallel_early_exit.py`). `error_policy`'s own tests
(`TestFailFastErrorPolicy`, `TestIgnoreErrorPolicy`) and the surviving `wait_all`/`first_success`/
unknown-policy edge case are untouched.

**Conformance matrix:** `specs/conformance/attractor-matrix.yaml` carries no row keyed to this
extension's join policies (Sec 18 is an EXTENSION-disposition mechanism outside the
canonical-spec row schema the matrix indexes; its one `k_of_n`/`quorum` mention is a historical
`notes:` field on row `ATX-M-000` describing the 2026-08-14 upstream-removal discovery, not an
assertion against this repo's code) -- there is no assertion to flip.

## 19. `wait.human` `freeform` Mode and Attachments

**What:** The human-gate node supports a `freeform` response mode (open text, not only
accelerator-key choices) and file attachments alongside the human's response.

**Why:** Review gates often need a paragraph of guidance or a file, not just an approve/reject
keypress.

**Compatibility:** Additive — accelerator-key gates behave as in canonical.

## 20. Tool Node: `parse_json`, `tool_env`, `tool.last_line`

**What:** `shape=tool` nodes support `parse_json` (parse stdout as JSON into context),
`tool_env` (inject env vars for the command), and expose `tool.last_line` as a routing key in
addition to `tool.output`.

**Why:** Tools that emit JSON or a terminal status line are common; routing on `last_line`
avoids brittle full-stdout matching (the canonical "prose-vs-JSON" hazard).

**Compatibility:** Additive — `tool.output` and existing tool routing are unchanged.

*Addendum (2026-12-09): **Stale `tool.last_line` is cleared to `""` across the complete tool-failure boundary.** `tool.last_line` is a per-tool routing sentinel introduced by §20 (not present in `contracts/external/attractor-spec-canonical.md` §4.10, which defines only `tool.output`). Previously, `ToolHandler` returned early on missing `tool_command`, pre-subprocess preparation errors, non-zero exit, handler timeout, or exception — and `PipelineEngine._await_node_bounded` synthesized a timeout `Outcome` after cancelling `ToolHandler` — without clearing `context["tool.last_line"]`. Under Step 1 edge selection (`attractor-spec-canonical.md` §3.3 — matching conditional edges ranked by weight then lexical `to_node`), a failing or timed-out tool node with a sibling `condition="context.tool.last_line=<X>"` edge and `condition="outcome=fail"` edge could match **both** via an earlier tool's stale value and silently route to whichever target ID sorted first alphabetically (the hazard TOPO-002 warns about). Clearing `tool.last_line` to `""` in both `context` and `Outcome.context_updates` across the complete tool-failure boundary (missing `tool_command`, preparation error, non-zero exit, handler timeout, engine-enforced tool timeout, and exception) closes this stale-sentinel leak while preserving `tool.output`, all successful tool routing, and `loop_restart=true` behavior unchanged. Pipelines should still guard sentinel edges with `outcome=success && context.tool.last_line=<X>` (clearing to `""` cannot make arbitrary inequality conditions such as `!=` fail-closed).*

*Clarification (2026-12-11, PR #151): Preparation exceptions retain canonical §3.5
retry classification and the prior sentinel while another attempt can run; cleanup
occurs when the engine records a terminal tool failure. Cleanup defaults an **absent**
`tool.last_line` outcome update to `""`, never overwrites a value expressly supplied
by the current node's fresh, valid `status.json` (including falsey values), and keeps
live context and recorded outcome updates consistent. This preserves frozen C2's
status-file precedence and canonical Appendix C's context-merge contract: current
verdict data is not stale state. Nested tool preparation exceptions remain
single-attempt but now enter ordinary FAIL-edge routing with cleared context and
outcome updates instead of returning before routing; non-tool exception handling
and cancellation propagation are unchanged.*

*Addendum (2026-09-07, issue #64 / support#506 / support#507, owner ruling): **A `tool_env` NAME
THAT IS NOT A POSIX IDENTIFIER IS NOW REFUSED — AT LINT AND AT STARTUP PREFLIGHT.** The clause
above says `tool_env` "injects env vars for the command". For a dotted context key it did not:
the handler uppercases each declared name, so `tool_env="human.gate.text"` was exported as
`HUMAN.GATE.TEXT`, which is not a POSIX environment-variable name. `tool_command` runs through
`/bin/sh` via `create_subprocess_shell`, and **dash DROPS an environment entry whose name is not
an identifier before exec'ing the child**. The command ran with the value absent, exited 0, and
the node reported SUCCESS. Measured on `/bin/sh -> dash`, the repro graph
(`printenv 'HUMAN.GATE.TEXT' > captured.txt`) produced `OUTCOME: success` and a **0-byte**
`captured.txt`. The shell asymmetry is why it survived undetected — bash PRESERVES such an entry,
so the same graph works on one host and silently loses the value on another:*

```
$ env "HUMAN.GATE.TEXT=v" /bin/dash -c 'printenv "HUMAN.GATE.TEXT" || echo DROPPED'
DROPPED
$ env "HUMAN.GATE.TEXT=v" /bin/bash -c 'printenv "HUMAN.GATE.TEXT" || echo DROPPED'
v
```

*A contributor diagnosed this precisely and fixed it in PR #41 by ALSO exporting a **sanitized
twin** name (dots → underscores, both forms emitted during a rollout window), ledgered as a new
section 20.1. That PR was reverted in #68 and **the owner declined to widen section 20 that way**.
Two reasons, both about what the graph MEANS rather than about the diff:*

- ***Sanitization invents a name the graph never wrote.*** `HUMAN_GATE_TEXT` appears in the
  subprocess environment though no author typed it. The graph's declared vocabulary and the
  subprocess's actual vocabulary then disagree, permanently — and every future reader has to know
  a transformation rule that lives only in the engine to reconcile them.
- ***Dual emission makes the disagreement load-bearing.*** Two names for one value means a
  consumer can depend on either, so the engine can never stop emitting either. A rollout-window
  convenience becomes a permanent second address space for the same data.

*There is no legitimate outcome behind a name that cannot become an environment variable: the
author either meant a valid key (a typo worth one clear error) or meant something this engine
cannot do (also worth one clear error). Substituting a name and saying nothing is the one answer
that is never right — the same fail-closed doctrine as section 36's provider preflight, reached
here by a punctuation character instead of a missing credential.*

***What changed, exactly.*** *Every name declared in `tool_env` must match `[A-Za-z_][A-Za-z0-9_]*`
(IEEE Std 1003.1 "Environment Variables"; deliberately ASCII-only, since a name that survives
`.upper()` as non-ASCII is no more exportable than a dotted one). A name that does not is refused
on **two** surfaces, both naming the node, the attribute, the offending name and the fix:*

- *`validate()`'s `tool_env_posix_identifier` rule, ERROR severity — so `dot-runner lint` exits 1
  and every validating run refuses. Deliberately in `validate()`, not among the lint-only
  TOPO/CMD/VOCAB rules, because a lint-only WARNING would leave the silent-loss path open.*
- *`preflight.check_tool_env_names`, unconditional at both entry points
  (`PipelineOrchestrator.execute` and `drive_engine`) — so `validate=False` does not reopen it.
  Zero nodes execute; the incident's empty output file is never created.*

*The two surfaces and the handler share ONE splitter (`graph.parse_tool_env_names` /
`non_identifier_tool_env_names`), so what is refused is exactly what would have been exported —
they cannot drift into disagreeing about what a given attribute says. The refusal message SHOWS a
valid spelling; **the engine never applies one**. That distinction is the whole ruling.*

***Scope.*** *EVERY node declaring `tool_env`, not only nodes whose handler resolves to `tool`.
Unlike `tool_command` — where the question is a handler MISMATCH — an unexportable name is invalid
wherever it is read, so no handler-type subtlety applies. Root graph only, matching the section 36
preflight's documented scope: a nested `dot_file` child's nodes are not visible at startup, and are
caught by linting that child file directly.*

***Compatibility.*** *Still additive, and no working graph changes behavior: a name this rule
refuses could never have reached the command under `/bin/sh` in the first place. The one shipped
`tool_env` call site in this repo (`fixture_tool_reads_param.dot`, `tool_env="content"`) is
unaffected, as is every dot-free name. The consumer-side fix — renaming the context keys to valid
identifiers — is resolver-dot-graph#142, which this ruling makes **required** rather than optional.*

## 21. Variable Expansion Beyond `$goal`: `$param` and `${key}`

**What:** Prompt/attribute substitution supports `$param` and `${key}` forms in addition to the
canonical `$goal`, resolving against pipeline context. Substitution remains simple string
replacement, not a templating engine (consistent with canonical §4.5).

**Why:** Pipelines need to thread context values (not just the goal) into prompts without a
full template language.

**Compatibility:** Additive — `$goal` behaves as in canonical; literals without `$`/`${` are
untouched.

## 22. `outcome=` Condition Resolves to `preferred_label` First

**What:** In edge conditions, the `outcome` key resolves to `outcome.preferred_label` when set
(via `report_outcome`), falling back to `outcome.status`. Canonical §10.4 defines `outcome` as
`outcome.status` only, with `preferred_label` as a separate key.

**Why:** Lets a node steer its own routing by emitting a `preferred_label` through
`report_outcome`, which is load-bearing for outcome-driven pipelines.

**Compatibility:** **Not behavior-neutral.** A canonical pipeline matching `outcome=<status>`
still works *unless* a node also sets a `preferred_label`, in which case `outcome=` matches the
label. Pipelines needing strict status matching should branch on the explicit status value.
Tracked as gap `ATX-5` in `SPEC_CONFORMANCE.md`.

---

## 23. `response_schema` Node Attribute (Structured Output)

> **This extension is NOT in the canonical attractor spec.** Canonical §4.5 explicitly keeps
> output format at the backend layer, outside the DOT pipeline language. This attribute is an
> additive, backward-compatible extension that is safe to ignore by spec-conformant backends
> that do not support it.

**What:** A node may carry a `response_schema` DOT attribute that declares a JSON Schema object
for its LLM response. When set, the pipeline engine passes a `ResponseFormat(type="json_schema",
json_schema=<schema>, strict=True)` to the `unified-llm-client`'s `generate()` call, requesting
provider-native structured output. The raw JSON text returned by the LLM is stored as the node's
output (`outcome.notes`) and the parsed object is also stashed in pipeline context under the node
ID for downstream use.

**Value forms — either of:**

- **Inline JSON object** (trimmed value starts with `{`): the attribute value is parsed directly
  as a JSON object. Example:
  ```dot
  extract [response_schema="{\"type\":\"object\",\"properties\":{\"name\":{\"type\":\"string\"}}}"]
  ```
- **File path** (any other value): resolved relative to the `.dot` file's directory (or the
  current working directory if the graph was loaded from an inline string). The file must contain
  a valid JSON object. Example:
  ```dot
  extract [response_schema="schemas/person.json"]
  ```

**Fail-loud:** If the value is neither valid inline JSON nor a readable file containing a valid
JSON object, `apply_transforms()` raises `ValueError` immediately with a clear message — no
silent skip, no proceeding without a resolved schema.

**Provider threading:** The resolved schema is passed as `ResponseFormat(type="json_schema",
json_schema=schema, strict=True)` to `unified_llm.generate()`. Provider mapping is handled by
the `unified-llm-client` library:
- OpenAI: native `response_format` JSON Schema mode.
- Gemini: `response_mime_type="application/json"` + `response_schema`.
- Anthropic: tool-extraction technique (the library synthesizes a `__structured_output__` tool).

**Spawn path limitation:** `response_schema` is **only** supported when the node executes via the
direct-LLM path (`AmplifierBackend` Path B or `DirectProviderBackend`). If a node with
`response_schema` routes through `AmplifierBackend._run_with_spawn` (Path A — full child
session), the engine returns `Outcome(FAIL)` with a clear message:
_"response\_schema is only supported on direct-LLM nodes (not spawned-agent nodes) yet."_

**Downstream:** The structured JSON string is set as `outcome.notes`. The parsed object (when
JSON is valid) is stored in pipeline context as `context[node.id]` for downstream nodes to
reference via `${node_id}` substitution or direct context lookup.

**Compatibility:** Fully additive and backward-compatible. Nodes without `response_schema` are
unaffected. Existing `.dot` files work without modification. Canonical spec-conformant backends
that do not read `response_schema` will silently treat it as an unknown attribute (per the
existing unknown-attr passthrough behaviour of `dot_parser.py::_apply_node`).

> **Disposition note (dated 2026-08-29, maintainer ruling, Lane F extensions-undo audit —
> BACK-OUT, deprecation window open):** Usage census (four repos, `.dot` files only): **zero
> shipped `.dot` graph anywhere declares `response_schema=`** — not in amplifier-bundle-
> dot-runner (this repo ships none outside its own test suite:
> `tests/test_response_schema.py`, `tests/test_fail_closed_outcomes.py`,
> `tests/test_direct_worker_merge.py`, `tests/test_tool_extraction_regression.py`), not in
> amplifier-bundle-attractor (`examples/**`, `.github/capsule-pipeline/**`), not in
> amplifier-resolver-dot-graph (its ~35 shipped pipelines under `pipelines/**`,
> `pipelines/subgraphs/**`, `evals/**`), not in amplifier-resolve. This is the clean
> zero-usage case the ruling's method calls for: `response_schema=` duplicates two channels
> that are both spec-native and already shipped — §25's fail-closed pure-JSON goal_gate
> verdict, and §41's `status.json` channel — and no pipeline anywhere relies on the
> provider-native structured-output path this attribute adds. Disposition: **BACK-OUT.**
> Mechanism removed behind a deprecation window: a loud, non-suppressible
> `DeprecationWarning` now fires from `transforms.py::resolve_response_schemas()` for every
> node that still declares `response_schema=` (RED-proofed by
> `tests/test_response_schema_deprecation_warning.py`); the attribute's behavior is otherwise
> completely unchanged through the window. Removal of the mechanism itself (the `response_schema`
> field on `Node`, `resolve_response_schemas()`, the `ResponseFormat` provider-threading path)
> is **not** done in this change and is filed as a follow-up (see this change's PR body).

### status: REMOVED (2026-08-31, maintainer ruling, Lane 1b -- `feat/extensions-walkback-2`)

**Ruling:** continuing the repair posture Sec 35's own REMOVED note set (same principle, same
repair effort): an extension whose job is already done by a spec-native alternative gets
REMOVED, not carried on a compatibility glide path. The BACK-OUT note above (dated 2026-08-29)
said mechanism removal was "not done in this change and is filed as a follow-up"; this note is
that follow-up. This entry's BODY (the attribute's two value forms, provider threading, the
spawn-path limitation, the fail-loud file/JSON parsing rules) stays put -- the ledger is
append-only and describes what shipped historically -- but none of it is live code any more as
of this note.

**Re-confirmed zero usage (four repos, same method as the 2026-08-29 census):** fresh shallow
clones of amplifier-bundle-attractor, amplifier-resolver-dot-graph, and amplifier-resolve, plus
this repo's own tree, still show **zero shipped `.dot` graphs** declaring `response_schema=`
anywhere. The only first-party Python hits outside this repo's own (now-deleted) test suite are:
(a) amplifier-bundle-attractor's `modules/loop-pipeline/**`, a vendored copy of THIS module, not
an independent consumer; and (b) one test in amplifier-resolve
(`tests/test_mcp_contract.py::test_validate_pipeline_response_schema_is_valid`) that exercises
this engine's own `validate()` path against a raw (pre-transform) `response_schema=` string --
it asserts the ABSENCE of a `response_schema_valid` diagnostic, an assertion that stays
trivially true once the rule no longer exists at all. Neither is a real production dependency;
both are unaffected by this removal.

**What actually changed:**

- `graph.py`: the `Node.response_schema` dataclass field and its entry in
  `_NODE_PROMOTED_ATTRS` are deleted. A `response_schema=` DOT attribute is now an ordinary
  unrecognized node attribute -- silently passed through per `dot_parser.py::_apply_node`'s
  existing unknown-attribute behavior, the same fate every other unlisted DOT attribute already
  gets. This is a deliberate **silent-ignore**, not a new loud-unknown special case: making one
  specific formerly-known attribute name loud while every other unknown attribute stays silent
  would itself be a new, undocumented divergence the engine does not otherwise draw.
- `transforms.py`: `resolve_response_schemas()`, `_resolve_response_schema_value()`, the
  `_RESPONSE_SCHEMA_DEPRECATION_MSG` constant, and the deprecation-warning call site are
  deleted; `apply_transforms()` no longer resolves or warns on this attribute.
- `validation.py`: `_check_response_schema()` (the `response_schema_valid` diagnostic rule) and
  its call site are deleted.
- `backend.py`: the `_run_with_spawn` guard that failed a `response_schema` node routed through
  the spawn path is deleted (a spawned node has no `response_schema` field left to check), and
  `_outcome_from_structured_output()` (the format-vs-verdict `Outcome` builder for schema nodes)
  is deleted outright.
- `workers/direct_worker.py`: the `ResponseFormat`/`response_format` construction, the
  `node.response_schema is not None` dispatch branch, and `_structured_output_result()` are
  deleted. `_structured_output_result()` also carried the Anthropic `__structured_output__`
  tool-call JSON-recovery fix (ATX-9) -- that recovery only ever fired on this schema path, so
  it has no other caller left to serve. Every node now runs the plain `_tool_loop_result()`
  path unconditionally.
- Tests deleted WITH the behavior, never weakened-kept: `tests/test_response_schema.py`,
  `tests/test_response_schema_deprecation_warning.py`, and
  `tests/test_tool_extraction_regression.py` in full -- the last one's entire premise
  (recovering JSON from a synthetic `__structured_output__` tool call) cannot occur once nothing
  ever requests `response_format` any more. `tests/test_fail_closed_outcomes.py` and
  `tests/test_direct_worker_merge.py` only referenced the deleted files in comments; those
  comments are updated, no test bodies changed.
- `SPEC_CONFORMANCE.md` rows ATX-8/ATX-9 are marked REMOVED with a dated addendum pointing here.
  `specs/conformance/attractor-matrix.yaml` carries no row keyed to this extension (Sec 23 is an
  EXTENSION-disposition mechanism outside the canonical-spec row schema the matrix indexes), so
  there is no assertion there to flip.

**Precedence, restated:** the two spec-native channels this attribute always duplicated are now
the whole of the structured-output story for a schema-shaped node: Sec 25's fail-closed
pure-JSON `goal_gate` verdict ladder (`_parse_outcome` against `result.text`), and Sec 41's
`status.json` audit-trail channel. Neither ever depended on `response_schema`, and both remain
unconditionally reachable exactly as before this removal.

---

## 24. Convergence Observability: Per-Iteration Records, `$iteration` Substitution, and `trace.jsonl`

> **This extension is NOT in the canonical attractor spec.** The canonical spec defines the run
> directory layout (Appendix C / Section 5.6) but does not specify per-iteration sub-directories
> or a `trace.jsonl` descent curve. This extension is additive and backward-compatible.

> **REFILED 2026-08-14 — this entry ALSO records a DIVERGENCE, not a pure addition.** The banner
> above is accurate for the three observability additions it was written about (per-iteration
> records, `$iteration`/`$loop_count`, `trace.jsonl`), but it under-states the `loop_restart`
> semantics those additions ride on, which the canonical spec *does* define. Canonical §2.7
> (`specs/canonical/attractor-spec-canonical.md:177`) specifies `loop_restart=true` as an edge
> attribute that **"terminates the current run and re-launches with a fresh log directory"**, and
> §3.2 step 7 (`:395-398`) implements that as `restart_run(...)` followed by a `RETURN` — the run
> ends. This engine instead performs an **in-process reset**: `$iteration`/`$loop_count` increment,
> completed nodes are cleared so they may execute again, the run directory is retained (gaining an
> `iteration_N/` sub-tree rather than a fresh root), and `context_updates` **survive** the restart.
>
> That divergence is deliberate, not drift: `docs/plans/2026-02-24-engine-enhancements-design.md:95-102`
> quotes the spec's terminate-and-relaunch wording and then specifies the in-process behavior
> instead. It is also load-bearing — `feedback_from=` accumulation (§29) reads the just-completed
> iteration's `node_outcomes` *before* they are cleared, `$iteration` continuity depends on a single
> in-process counter that a relaunch would reset, and preserved `context_updates` are the channel by
> which attempt N+1 learns what attempt N found. A spec-literal terminate-and-relaunch would break
> all three. Ledgered as `ATX-12` in `SPEC_CONFORMANCE.md`.
>
> **depends-on:** none
>
> **upstream action:** declining, reason: `strongdm/attractor` has had no commits since
> 2026-03-17, has issues disabled, and its own open community spec-correction PRs (#9, #10)
> have sat unmerged for 4+ months — filing there would not land. The divergence is tracked
> here instead.

**What:** Three coordinated additions that make the attractor convergence claim measurable:

1. **Per-iteration node records** — on each `loop_restart` edge traversal the engine creates
   `logs_root/iteration_N/<node_id>/status.json` alongside the existing flat
   `logs_root/<node_id>/status.json` (backward compat). Each iteration's records are preserved;
   a 10-iteration run yields 10 complete per-iteration snapshots, none overwritten.

2. **`$iteration` / `$loop_count` context keys** — the engine seeds `iteration` and `loop_count`
   into `PipelineContext` at pipeline start (value `"0"`) and increments both on every
   `loop_restart`. Because the substitution machinery (`substitution.py`) already expands `$key`
   from context, `$iteration` and `$loop_count` are immediately usable in `prompt` attributes
   and `tool_command` strings without any additional wiring.

3. **`trace.jsonl` descent curve** — the engine appends one JSONL record to
   `logs_root/trace.jsonl` after every node completion (including skipped nodes). Record shape:
   ```json
   {"iteration": 0, "node_id": "work", "status": "success", "preferred_label": "go",
    "duration_ms": 42.1, "ts": "2024-01-01T00:00:00+00:00"}
   ```
   The file is append-only and engine-written (not hook-derived), so it survives without any
   hook configured. Reading it across all iterations gives the descent curve: gate signals and
   durations per node per iteration.

4. **`attractor trace <run-dir>` CLI subcommand** — reads `trace.jsonl` and prints a
   human-readable summary of iterations, nodes, statuses, and durations. Exits 0 even if no
   `trace.jsonl` exists (run directories that predate this extension).

**Why:** The attractor claim is *convergence*: work descends toward a verified sink. Without
per-iteration records, "converged" and "got lucky once" are indistinguishable. `trace.jsonl` is
the empirical form of the convergence claim — a descent curve that can be plotted, compared
across runs, and used as evidence in evals. `$iteration` lets pipeline authors write prompts
that reference the current iteration number (e.g. "This is attempt $iteration — previous
attempts failed because…").

**Canonical spec note:** The canonical spec should gain matching vocabulary for per-iteration
run directories and a trace artifact in the Appendix C run-directory layout section. Until then,
this extension documents the behavior here.

**Backward compatibility:** Fully additive.
- Existing pipelines that do not use `loop_restart` see no change (iteration stays `"0"` and
  `trace.jsonl` records only that single pass).
- The flat `logs_root/<node_id>/status.json` path is preserved alongside the new
  `iteration_N/<node_id>/status.json` path — existing consumers that read the flat path are
  unaffected.
- `$iteration` and `$loop_count` in context are new keys; existing pipelines that happen to
  use those names as their own context keys will see them overwritten at pipeline start and on
  each `loop_restart`. Pipeline authors should treat `iteration` and `loop_count` as reserved
  context key names going forward.

**Implementation locations:**
- `engine.py: _initialize_context()` — seeds `iteration` and `loop_count` to `"0"` at start
- `engine.py: run() Step 6 (loop_restart)` — increments and re-seeds both keys on restart
- `engine.py: _write_node_status()` — writes iteration-scoped path and appends to `trace.jsonl`
- `modules/pipeline-runner/amplifier_module_pipeline_runner/cli.py: cmd_trace()` — trace subcommand

---

## 25. Fail-Closed Goal-Gate Outcomes

> **This extension DIVERGES from canonical spec §4.5.** The canonical spec pseudocode (§4.5,
> `CodergenHandler`) returns `Outcome(status=SUCCESS, notes="Stage completed: …")` unconditionally
> for any non-empty string response. This extension changes that behavior for `goal_gate=true`
> nodes. See walk-upstream note in `PRINCIPLES.md`.
>
> **depends-on:** none
>
> **upstream action:** declining, reason: `strongdm/attractor` has had no commits since
> 2026-03-17, has issues disabled, and its own open community spec-correction PRs (#9, #10)
> have sat unmerged for 4+ months — filing there would not land. The divergence is tracked
> here instead.

### Incident motivation

2026-07-28: a 20-node pipeline ran 2.4 hours via the standalone attractor CLI and exited
`status=success` with zero work product. The convergence judge node (marked `goal_gate=true`)
wrote "NOT CONVERGED — 2 of 7 criteria pass. The networking implementation does not work and
the harness was never created." — and was recorded `outcome=success` because `_parse_outcome`'s
final fallback converted the plain-prose response to SUCCESS. The designed replan loop
(`max_retries=4, retry_target=analyze_plan`) never fired. This extension closes that class of
false success.

### What the canonical spec says

Canonical spec §4.5 `CodergenHandler` pseudocode:

```
any string response → write response.md → Outcome(status=SUCCESS, notes="Stage completed: …")
```

This is unconditional: even a response that literally says "NOT CONVERGED" is recorded as
SUCCESS. The spec is fail-open by design (it assumes the node's prose is advisory and routing
is the caller's responsibility).

### What this extension does instead

**Scope decision: goal_gate=true nodes only.** A global default flip to RETRY/FAIL for all
plain-text responses would break nearly every existing pipeline (most `box` nodes in tutorials
and examples end in prose — see backward-compat inventory below). The fail-closed contract
applies only when the node carries `goal_gate=true`, which already signals that the node's
outcome is load-bearing for pipeline exit.

**The verdict-recovery ladder is preserved.** `_parse_outcome` already tries (in order):
1. Fenced JSON (` ```json … ``` `) → strip fence, parse as JSON
2. Pure JSON (`stripped.startswith("{")`) → parse, honor `status` field
3. Embedded verdict recovery → find last balanced `{…}` in prose, parse if it carries `status`

The fail-closed rule sits **below** this ladder. Only when every recovery attempt has failed
(the output is genuinely plain prose with no parseable verdict) does the fail-closed rule fire.
Judges that emit prose + trailing JSON verdicts keep working via path 3.

**Status choice: RETRY, not FAIL.** FAIL is fail-fast — it does not traverse plain edges
(EXTENSIONS.md §16; `edge_selection.py:79-101`). A naive FAIL default would convert observer/
reporter nodes with only plain out-edges into hard stops. RETRY respects `max_retries` (then
degrades to FAIL) and is the appropriate signal for "try again with an explicit verdict." When
`max_retries=0`, RETRY degrades immediately to FAIL at the goal-gate check.

**`is_explicit` field on `Outcome`.** A new `is_explicit: bool` field (default `False`)
distinguishes an asserted verdict from a defaulted one. `is_explicit=True` is set by every
producer with an unambiguous verdict mechanism:

- `report_outcome` tool call (tool-loop, direct-provider, and spawn paths)
- pure JSON / fenced JSON / recovered embedded JSON verdicts (`_parse_outcome`)
- a tool (parallelogram) node's exit code — 0 is an explicit success, nonzero an explicit
  fail (`handlers/tool.py`); the exit code IS the verdict
- **verdict-shaped** `response_schema` structured output — a captured `report_outcome`
  call or a `status` field with a recognized value (see policy decision below)
- deterministic handler verdicts that cannot be LLM-defaulted: human-gate selections and
  freeform input (`handlers/human.py`), structural no-op SUCCESS (`start`/`exit`/
  `conditional` handlers), fan-in ranking (`handlers/fan_in.py`), and parallel join-policy
  aggregation (`handlers/parallel.py`)

`is_explicit=False` marks defaulted statuses: the plain-prose fallback, empty-response
defaults, a spawn wrapper's status-only completion, **non-verdict** structured output
(parseable or not — format is not a verdict), and config/environment failures (timeout,
missing `tool_command`, handler exception) where no verdict was produced.

**Enforcement is two-layer (belt and suspenders).**

1. *Parser layer:* `_parse_outcome` returns RETRY (not SUCCESS) for plain-prose goal_gate
   responses, so retry machinery fires at the node.
2. *Gate layer (centralized):* `_check_goal_gates()` treats a gate as satisfied only when
   `outcome.is_success AND outcome.is_explicit` (`engine.py`). This closes bypass paths that
   never reach the parser's plain-prose rung — notably the spawn path's status-only SUCCESS
   and unparseable structured output.

`is_explicit` is therefore load-bearing at the gate check, not just observability metadata.
Any new Outcome producer must classify itself: set `is_explicit=True` iff the status comes
from an unambiguous verdict mechanism.

**`response_schema` policy decision (corrected in independent review round 2).**
**Format ≠ verdict.** Parseable schema output proves the model followed the requested
FORMAT; it does not prove the node asserted a VERDICT. Schema-parsed output is explicit
ONLY when it carries a recognized verdict, routed through the same verdict ladder as every
other path: a captured `report_outcome` tool call (authoritative), or a `status` field
whose value is a recognized StageStatus. Generic structured output — `{"name": "Alice"}`,
`{"assessment": "NOT CONVERGED"}` — stays DERIVED (`is_explicit=False`): the node still
returns SUCCESS (ordinary schema nodes are unchanged), but a `goal_gate=true` schema node
cannot satisfy its gate with it. The original round-1 policy ("parseable schema output IS
explicit") was a false-success side door: a goal_gate structured-output judge returning
`{"assessment": "NOT CONVERGED"}` — or a name-extraction payload — would have shipped
success. Both structured-output paths (`backend.py` tool-loop and
`DirectProviderBackend.run()`) share one classifier
(`backend._outcome_from_structured_output`); empty or unparseable schema output also
stays `is_explicit=False`, so a goal_gate schema node fails closed in every non-verdict
case.

**CodergenHandler string path.** When a backend returns a raw string (the spec §4.5
`CodergenHandler` path — exercised by simple/custom backends and test doubles), a
`goal_gate=true` node's string is routed through the verdict-recovery ladder
(`_parse_outcome`): JSON verdicts are honored, plain prose returns RETRY. This implements in
our own handler the exact goal_gate check the walk-upstream note recommends for the spec.
Non-goal_gate string responses keep the unconditional-SUCCESS wrap (spec §4.5 preserved).

**Spawn-path consistency.** `_outcome_from_spawn_result()` returns `is_explicit=False` when
recovering from the orchestrator's completion status alone (no `report_outcome`, no JSON). A
goal_gate child that produces no final text and no report_outcome cannot satisfy its gate via
the spawn wrapper's status field alone — the gate layer rejects it.

### Backward-compat inventory

**Producer classification (every Outcome-producing path that can reach a goal-gate check):**

| Producer | Verdict mechanism | `is_explicit` |
|---|---|---|
| `report_outcome` tool call (tool-loop / direct-provider / spawn metadata) | asserted by node | `True` |
| Pure / fenced / embedded JSON verdict (`_parse_outcome`) | asserted by node | `True` |
| Tool node exit code (`handlers/tool.py`) — 0 and nonzero | process exit code | `True` |
| `response_schema` output carrying a verdict — captured `report_outcome`, or `status` field with a recognized value (`backend._outcome_from_structured_output`) | verdict via the standard ladder | `True` |
| `response_schema` output WITHOUT a verdict — generic data such as `{"name": "Alice"}`; also empty/unparseable | format only, no verdict | `False` (gate fails closed) |
| Plain-prose fallback (`_parse_outcome`) | none — defaulted | `False` (+ RETRY for goal_gate) |
| Codergen string-wrap for non-goal_gate nodes (spec §4.5) | none — defaulted | `False` (not gate-relevant) |
| Spawn status-only completion (`_outcome_from_spawn_result`) | wrapper status, not node verdict | `False` (gate fails closed) |
| Empty response (any path) | none | `False` (FAIL) |
| Tool timeout / missing `tool_command` / handler exception | environment failure | `False` (FAIL — not gate-relevant) |
| Human gate selection / freeform input (`handlers/human.py`) | deterministic human action — cannot be LLM-defaulted | `True` |
| Human gate SKIPPED (`handlers/human.py`) | deterministic interviewer decision | `True` (FAIL) |
| Start / Exit / Conditional structural no-ops | deterministic structural SUCCESS — no LLM in the loop | `True` |
| Fan-in ranking verdict (`handlers/fan_in.py`) | deterministic aggregation over branch statuses | `True` |
| Fan-in with no `parallel.results` (`handlers/fan_in.py`) | environment/wiring failure | `False` (FAIL) |
| Parallel join-policy verdict, incl. no-branch SUCCESS (`handlers/parallel.py`) | deterministic counting rule over branch statuses | `True` |
| Parallel branch exception / missing engine (`handlers/parallel.py`) | environment failure | `False` (FAIL) |
| Manager-loop stop/guard completion (`handlers/manager_loop.py`) | the child's verdict | propagates child's `is_explicit` |
| Manager-loop cycle exhaustion / config failure (`handlers/manager_loop.py`) | environment failure | `False` (FAIL) |
| Folder / pipeline (subgraph) node (`handlers/pipeline.py`) | child pipeline's terminal outcome — CAN carry a defaulted LLM completion | propagates child's `is_explicit` (outcome returned verbatim) |

**Shipped examples with `goal_gate=true` nodes (complete sweep of `examples/`):**

| File | Gate node(s) | Behavior delta |
|---|---|---|
| `examples/patterns/task-runner.dot` | `verify`, `verdict` (parallelogram tool gates) | **None** — tool exit codes are explicit verdicts; gates satisfied on exit 0 exactly as before |
| `examples/pipelines/practical/feature-build.dot` | `integration_test` (LLM, retry_target=self) | Plain-prose completion now RETRYs instead of silently satisfying the gate |
| `examples/pipelines/02-plan-implement-test.dot` | `implement` (LLM) | Same — explicit verdict (report_outcome / JSON) now required |
| `examples/pipelines/04-retry-with-fallback.dot` | `implement`, `simple_implement` (LLM) | Same |
| `examples/pipelines/10-full-attractor.dot` | `implement_backend`, `implement_frontend` (LLM) | Same |
| `examples/pipelines/practical/pr-review.dot` | `generate_comments` (LLM, no retry_target) | Same; with no retry_target an unsatisfied gate ends the pipeline FAIL (see hazard note) |
| `examples/pipelines/practical/multi-lens-review.dot` | `synthesize` (LLM, no retry_target) | Same |
| `examples/pipelines/practical/refactor.dot` | `snapshot_tests` (LLM, retry_target=self) | Same |
| `examples/pipelines/practical/test-gen.dot` | `write_tests` (LLM, retry_target) | Same |

For the LLM gate nodes above this is the intended breaking change: in the default Amplifier
backend the child session has the `report_outcome` tool available and is prompted to use it;
completions that end in bare prose now RETRY (then degrade to FAIL) instead of silently
recording success — which is the incident class this extension closes.

**Tests affected and updated in this change:**

| Test | Why affected | Resolution |
|---|---|---|
| `test_goal_gate_retry_clears_failures.py` (3 tests, tool-node gates) | tool exits lacked `is_explicit` | fixed by `handlers/tool.py` (exit codes are explicit) |
| `test_pipeline_e2e.py::TestGoalGate::test_success_with_satisfied_gate` | `SuccessBackend` returned plain prose | `SuccessBackend` now returns a pure-JSON verdict |
| `test_pipeline_e2e.py::TestGoalGate::test_retry_on_unsatisfied_gate` | `RetryThenSucceedBackend` Outcome lacked `is_explicit` | double now sets `is_explicit=True` |
| `test_pipeline_e2e.py::TestSpecSmokeTest::test_step3_execute` | `SuccessBackend` plain prose on `goal_gate` node | same `SuccessBackend` fix |
| `tests/test_backend.py:576` `test_backend_plain_text_returns_success` | tests a **non**-goal_gate node | unaffected (plain prose → SUCCESS preserved) |
| `tests/test_backend.py:1096` `test_parse_outcome_plain_text_returns_success` | `_parse_outcome` with no `node` arg | unaffected |
| `tests/test_goal_gates.py` | MockBackend returns explicit Outcomes | updated with `is_explicit=True` on mock verdicts |

**Plain-edge silent-hard-stop hazard:** Observer and reporter nodes that have only plain
out-edges and no `goal_gate=true` are **unaffected** — they still get SUCCESS for plain prose
(spec §4.5 preserved). For `goal_gate=true` nodes with only plain out-edges, the RETRY status
will not traverse those edges (RETRY routes like FAIL for edge selection). Authors should
ensure goal_gate nodes have explicit `condition="outcome=fail"` or `retry_target` edges, or
use `report_outcome` / JSON verdicts to produce the expected routing signal. The lint sweep
(`test_examples_lint_clean.py`) and `dot_graph validate` catch isolated nodes and missing
fallback edges.

### Walk-upstream note

The canonical spec §4.5 default should change to: when a node carries `goal_gate=true`, a
plain-prose response (no JSON, no `report_outcome`) must NOT be recorded as SUCCESS. The
recommended upstream change is to add a `goal_gate` check in `CodergenHandler` before the
final SUCCESS fallback, returning RETRY (or FAIL with a clear message) instead. Until the
upstream spec adopts this, this extension documents the divergence.

### Implementation locations

- `backend.py: _parse_outcome()` — fail-closed rule at the final rung; `node` parameter added
- `backend.py: _outcome_from_spawn_result()` — status-only success is `is_explicit=False`
- `backend.py: _run_with_spawn()` — passes `node=node` to `_parse_outcome`
- `backend.py: _run_with_tool_loop()` — passes `node=node` to `_parse_outcome`; no-text path
  now returns FAIL for goal_gate nodes (consistent with spawn path's empty→FAIL); non-goal_gate
  no-text keeps the spec §4.5 SUCCESS default; structured-output path delegates to
  `_outcome_from_structured_output` (verdict-shaped → explicit; generic data → derived)
- `backend.py: _outcome_from_structured_output()` — the single structured-output classifier
  shared by both backends (format ≠ verdict; see policy decision above)
- `__init__.py: DirectProviderBackend.run()` — passes `node=node` to `_parse_outcome`; same
  no-text scoping; structured-output path delegates to the shared classifier
- `outcome.py: Outcome` — `is_explicit: bool = False` field added
- `handlers/tool.py: ToolHandler.execute()` — exit-code outcomes are explicit verdicts
  (`is_explicit=True` for both exit 0 → SUCCESS and nonzero → FAIL); timeout, missing
  `tool_command`, and handler exceptions remain non-explicit (no verdict was produced)
- `handlers/codergen.py: CodergenHandler.execute()` — goal_gate string responses are routed
  through `_parse_outcome` (verdict ladder + fail-closed); non-goal_gate string responses keep
  the spec §4.5 unconditional-SUCCESS wrap
- `handlers/human.py` — selections, freeform input, and SKIP are explicit (deterministic
  human/interviewer actions); a `goal_gate=true` human gate is satisfiable
- `handlers/start.py`, `handlers/exit.py`, `handlers/conditional.py` — structural no-op
  SUCCESS is explicit (deterministic, no LLM in the loop)
- `handlers/fan_in.py`, `handlers/parallel.py` — aggregation/join-policy verdicts are
  explicit (deterministic rules over branch statuses); wiring/environment failures stay
  non-explicit
- `handlers/manager_loop.py` — stop/guard completions propagate the child's `is_explicit`;
  exhaustion and config failures stay non-explicit
- `handlers/pipeline.py` — returns the child outcome verbatim, so the child's `is_explicit`
  propagates (a folder node's outcome CAN carry a defaulted LLM completion)
- `engine.py: _check_goal_gates()` — centralized gate enforcement:
  `gate_satisfied = outcome.is_success and outcome.is_explicit`. The gate DOES consult
  `is_explicit` directly; this is what closes the spawn status-only bypass and any future
  producer that forgets to classify itself
- `engine.py: _write_node_status()` and `handlers/codergen.py: _write_status()` —
  `is_explicit` is serialized into every `status.json` (flat + iteration-scoped) and every
  `trace.jsonl` record, making it durable audit data rather than an in-memory-only flag

---

## 26. Worker-Session Observability: Durable `response.md` + Real Session-Event Persistence

> **This extension is additive** — it implements the canonical spec's own run-dir layout
> contract (§5.6 requires per-node `prompt.md`/`response.md`) and adds worker-session event
> persistence the spec does not specify. It also FIXES a spec self-contradiction; see the
> walk-upstream note below.

### Incident motivation

Worker sessions inside a pipeline run were write-only compute: they thought, acted, and
vanished. Three separate post-mortems (one on the 2026-07-28 external incident that also
motivated §25, two on internal runs) all dead-ended on the same missing evidence:

- The node's full final response survived only as a ~200-char scrap
  (`notes="Plain text response: {output[:200]}"` / `last_response[:200]`), because the
  codergen handler wrote `response.md` only when the backend returned a *string* — and the
  production `AmplifierBackend` spawn path always returns an `Outcome`, early-returning past
  the write. Diagnostic analyses produced by pipeline nodes were cut off mid-sentence.
- The `session_id` recorded in `status.json` was a dangling pointer: no `events.jsonl` or
  `transcript.jsonl` existed anywhere on disk for spawned worker sessions (foundation's spawn
  path never persists; see walk-upstream note). "Which tools did the worker call?" — the
  first question of every wrong-but-plausible audit — was unanswerable.

### What this extension does

**1. Full-response durability (`Outcome.response_text` → `response.md`).**
`_parse_outcome()` (backend.py) now carries the verbatim child output on
`Outcome.response_text` — set on every return path, *before* any truncation. The codergen
handler writes it to `<stage_dir>/response.md` on the Outcome path, closing the early-return
gap. The field is a file-write concern only: it is NOT serialized into `status.json`,
`trace.jsonl`, or `context_updates`, and the ≤200-char `last_response` context truncation is
unchanged (context economy working as designed).

**2. `session_id` in the codergen early-writer.** The engine's status writers already
serialize `session_id`; the codergen handler's own `_write_status()` now does too, so the
Outcome path never leaves a status record without its join key.

**3. Real worker-session event persistence.** The worker's actual event stream is captured
and persisted per session:

- `amplifier_module_loop_pipeline.worker_observability` exposes a `ContextVar`
  (`current_worker_sessions_dir`); the codergen handler sets it to `<stage_dir>/sessions`
  for the duration of each backend call (try/finally-reset, task-local so parallel branches
  cannot cross-talk).
- `hooks-pipeline-observability` — already mounted into the parent session by the
  attractor-core behavior, and composed into **every spawned worker session** by
  `PreparedBundle.spawn`'s parent+child bundle composition — registers a
  `SessionEventPersister` that appends each received event to
  `<stage_dir>/sessions/<session_id>/events.jsonl`. The `session_id` comes from the event
  payload itself: the amplifier-core kernel merges it into every event via
  `hooks.set_default_fields` at session construction.
- Persisted events (curated for forensic value; streaming deltas excluded):
  `session:start`, `session:resume`, `session:end`, `prompt:submit`, `prompt:complete`,
  `tool:pre`, `tool:post`, `orchestrator:complete`. Record shape is the standard session
  observer shape — `{"event": <name>, "timestamp": <utc-iso>, "data": {...}}` — one JSON
  object per line, append-only.

These are the events the worker's own orchestrator/kernel emit as they happen (e.g.
loop-agent's `tool:pre`/`tool:post` at tool-execution time) — captured, not reconstructed.
An earlier design that fabricated a 3-event ledger after the child completed was rejected in
review: a synthetic record cannot answer "which tools did the worker call?" and amounts to a
second, invented session store.

### Forensic navigation contract

Starting from ONLY the run dir:

```
<logs_root>/<node_id>/status.json        → read "session_id"
<logs_root>/<node_id>/sessions/<session_id>/events.jsonl
                                         → the worker's real event stream
<logs_root>/<node_id>/response.md        → the worker's full final response
```

### Walk-upstream note: where persistence belongs

Session persistence is a *session* concern owned by amplifier-foundation: ordinary sessions
persist `events.jsonl`/`transcript.jsonl` under `~/.amplifier/projects/<project>/sessions/<id>/`
(`amplifier_foundation/session/store.py`, `finder.py`). On this stack that idiom never fires
for pipeline workers: `PreparedBundle.spawn()` has **zero persist call sites** —
`DEFAULT_SESSIONS_ROOT` is never written for spawned children; they are ephemeral by
construction. The right long-term home for worker persistence is therefore foundation's spawn
path (an upstream change to a different repo). Until that exists, this bundle captures the
real event stream at the seam it owns — the hooks module it already mounts into every worker
session — and persists it in the run dir, which is (a) the canonical pipeline-scoped forensic
record (`prompt.md`, `response.md`, `status.json` already live there) and (b) durable in
CI/sandbox environments where `$HOME` is ephemeral. Standard file name, standard record
shape, real events — pointers stay resolvable without inventing a parallel session store.

**Spec self-contradiction (flagged upstream):** canonical spec §5.6 *requires* per-node
`prompt.md` and `response.md` in the run-dir layout, and its conformance checklist asserts
`artifacts_exist(logs_root, <node>, ["prompt.md", "response.md", "status.json"])` — yet the
spec's own CodergenHandler pseudocode contains an
`IF result is an Outcome: write_status(stage_dir, result); RETURN result` early-return that
skips the `response.md` write for Outcome-returning backends. The shipped handler had
faithfully transcribed that self-contradiction. This extension implements the layout
contract; the spec's pseudocode should be corrected to match its own §5.6.

### Files touched

- `modules/loop-pipeline/amplifier_module_loop_pipeline/outcome.py` — `response_text` field
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` — `_parse_outcome()`
  sets `response_text` on all return paths
- `modules/loop-pipeline/amplifier_module_loop_pipeline/worker_observability.py` — the
  ContextVar seam (new)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/codergen.py` — Outcome-path
  `response.md` write, ContextVar set/reset, `session_id` in `_write_status()`
- `modules/hooks-pipeline-observability/amplifier_module_hooks_pipeline_observability/session_events.py`
  — `SessionEventPersister` (new), registered in the module's `mount()`

### Compatibility

Fully backward-compatible and fail-safe:

- Existing pipelines run unchanged; `last_response` truncation and spawn/continuity semantics
  (thread transcripts, CR-1 invariant) are untouched.
- Persistence degrades to a silent no-op at every missing seam: hooks module not mounted →
  no subscriber; loop-pipeline not importable in the mounting session → resolver returns
  `None`; ContextVar unset (session not spawned by a codergen node) → no write; event without
  `session_id` → skipped. Persister handlers never raise into the session.
- `response.md` is written only when `response_text` is present; infrastructure-failure
  Outcomes (no child output) skip it.

*Addendum (2026-08-17): the persister now REDACTS SECRET-SHAPED MATERIAL AT WRITE TIME (issue
#198), and the "Compatibility" bullet above about silent no-ops does NOT extend to this — a
redaction failure is loud. Incident 2026-08-11: a worker agent ran a tool that dumped its
environment, and the "captured, not reconstructed" property this entry is built on — the
persister writes the worker's REAL `tool:post` payload — meant a literal `OPENAI_API_KEY` value
of the `sk-proj-...` shape (spelled apart here so this ledger is not itself secret-shaped
material) was written verbatim into `<stage_dir>/sessions/<id>/events.jsonl`, which CI then
uploaded inside a PUBLIC run-evidence artifact. (Artifacts deleted, key rotated; a workflow-level scrub-before-upload was added
separately.) That guard sits at the UPLOAD door, one hop downstream of the leak: it can only
clean a file that already holds the credential, and it protects exactly one consumer — anything
else reading the run dir (a maintainer tailing the file, a bug report pasting it, a sandbox that
syncs it) still read a live key. Defense in depth belongs at the WRITE seam, which is
`SessionEventPersister._serialize` — the single place event bytes become file bytes.

**Mechanics.** Each record is serialized, passed through the module's own
`redaction.redact_text`, re-parsed as a validity self-check, and only then appended; each matched
span becomes `[REDACTED:<shape>]`. Redaction runs on the SERIALIZED LINE rather than by walking
the payload because the leak was nested inside a `tool:post` result STRING — a walker has to be
right about every nesting depth, container type and `default=str` coercion, while the serialized
line has no blind spots: whatever is about to be written is exactly what is inspected.

**Shape-targeted, deliberately NOT entropy.** The shapes are a copy of layers 1 and 2 of this
repository's canonical detection set (`.github/capsule-pipeline/scrub_secrets.py`): the known
token prefixes (`sk-`, `github_pat_`, `gh[posur]_`) and end-anchored sensitive `NAME=value`
assignments. Layer 4, the high-entropy heuristic, is NOT ported, and that is the load-bearing
scoping decision rather than an omission — it was MEASURED WRONG on this exact file class
(issue #206: worker-session `events.jsonl` is legitimately full of digests, base64 fragments and
request ids; it blocked the evidence upload on 4 of 4 real runs, and produced 487 entropy-only
findings on run 31689374533). At the upload door a false positive costs one run's evidence; at
the WRITE seam it costs that evidence PERMANENTLY, because the original bytes are never written
at all — which would defeat the forensic-navigation contract above. `redaction.py` is a local
copy and not an import: the canonical script lives under `.github/`, is deliberately stdlib-only
so it runs on a bare Actions runner, and is not a package this module may depend on. A drift
tripwire test loads it BY PATH and asserts the two pattern sets are still identical, so two
copies cannot quietly become two behaviors.

**Loud, never silent.** A scrubbed record carries a top-level
`"redaction": {"count": N, "shapes": [...]}` block beside the inline markers. A CLEAN record is
byte-identical to what this entry originally specified — the key appears only when something was
actually removed — so the record shape documented above still holds for every event that had
nothing to redact, and existing session tooling reading `event`/`timestamp`/`data` is unaffected.
**Fail-loud on redaction failure:** if the machinery raises, the payload is WITHHELD and a
`{"error": <exception type>, "payload_withheld": true}` marker is written in its place. Falling
back to the raw write would resurrect the exact leak; only the exception TYPE is recorded,
because an exception MESSAGE can quote the very bytes that failed to redact.

**Honest residuals.** The canonical set's layer 3 (redacting the literal VALUES of the env vars
the CI job holds) is not ported — it is a workflow-context mechanism, and making write-time
redaction depend on ambient process environment would be non-deterministic and untestable at
this seam; the incident's own credential is covered here twice over, by shape and by assignment.
And the assignment rule matches `NAME=value`, not a JSON key spelled `"api_key": "..."`, so a
SHAPELESS credential in a structured field remains the upload gate's job rather than being
closed by widening a pattern that has already corrupted a shipped artifact once (PR #205). Files:
`modules/hooks-pipeline-observability/amplifier_module_hooks_pipeline_observability/redaction.py`
(new), `.../session_events.py` (`_serialize`). Pinned by
`modules/hooks-pipeline-observability/tests/test_session_events_redaction.py`, which holds all
four directions at once — secret-shaped material redacted AND loud; an innocent runtime-random
value surviving VERBATIM in the same event (the no-over-redaction pin, measured against the
entropy heuristic that WOULD have eaten it); the redaction proved to be AT the write seam
(`events.jsonl` opened exactly once, append-only, the bytes handed to `write()` already clean,
so no post-hoc rewrite could be what cleaned it); and the fail-loud path.*

*Addendum (2026-09-06, issue #64): **THIS ENTRY'S FORENSIC NAVIGATION CONTRACT WAS DEAD ON THE
NAMED-WORKER PATH, IN BOTH DIRECTIONS, FOR EVERY RUN.** Not degraded — dead, silently, while every
test above stayed green. Measured on capsule-specify run 34039364352: four agent nodes ran 42, 84,
47 and 38 minutes; every node's `status.json` carried `"session_id": null`; not one `events.jsonl`
existed anywhere in the run dir. "84 minutes of what?" was unanswerable. Three independent causes,
each individually sufficient:*

***1. The join key was dropped by the status-file override.** `status_file.read_status_override()`
built a fresh `Outcome` from the node-written `status.json`'s own fields and returned it in place
of the handler's — silently discarding `session_id` and `response_text`. Both are ENGINE-SIDE
provenance: established on this side of the seam, before the file is ever read, and unknowable to
a spawned worker. Every node that writes its own verdict — which is every node a pipeline actually
asks one from — therefore landed a null join key, so the "read `session_id`, then open
`sessions/<session_id>/events.jsonl`" contract above could not be entered at step one. Fixed by
CARRYING both from the handler outcome onto the file-derived candidate; the file still wins on
every field it actually speaks about, and these two it never speaks about at all.*

***2. The persister was never mounted.** This entry's own mechanism paragraph says
`hooks-pipeline-observability` is "already mounted into the parent session by the attractor-core
behavior, and composed into every spawned worker session by `PreparedBundle.spawn`'s parent+child
bundle composition". The composition half is true. The premise is not, for any `--worker` run:
`pipeline-runner`'s `default_worker._synthesize_agent_bundle_yaml()` composes the run's BASE
bundle itself (it REPLACES `runner._bare_base_bundle()`), and it emitted `providers:`, `tools:`,
and `session:` — but no `hooks:` section at all. With nothing to compose, both halves of the
ContextVar seam no-oped forever. This is the third instance of one recurring bug in that one
function: issue #338 restored the missing `providers:`, a later live-gate finding restored the
missing `tools:`, and this restores the missing `hooks:`. It survived both earlier fixes because
it is the only one of the three that breaks NOTHING a run can feel — a missing provider kills the
run instantly, a missing tool surface kills every `must_write=` contract within minutes, a missing
observer just makes the run unobservable and ships a capsule anyway. Fixed via
`default_worker._HOOK_MODULE_SOURCES`, using the same runtime `source:` mechanism the providers
and tools already use.*

***3. LLM-call boundaries were not in the persisted set.** The curated list above
(`session:start` … `orchestrator:complete`) answers "which tools did the worker call?" but not
"where did the wall clock go?" — and on these nodes the honest answer is overwhelmingly "waiting
on the model", which no tool event can show. `provider:request`, `provider:response` and
`provider:error` are now persisted. This is NOT a relaxation of the streaming-delta exclusion:
`*_delta`/`content_block:*` remain excluded as UI cadence, whereas these are call BOUNDARIES —
exactly one bracketed pair per provider call, and with each record's own `timestamp` that pair IS
the call's start and end. `loop-agent`'s `provider:request` now carries `{"model": ...}` (it
emitted `{}`), so calls in a stream are attributable to a model.*

***Consumers added at the CI seam,** because a contract nothing reads is a contract nothing
notices breaking: `.github/capsule-pipeline/node_timing_table.py` joins `trace.jsonl` to these
streams and prints per-node duration / LLM calls / tool calls / longest single call into the job
summary — rendering "not captured" as `-` and never as `0`, and reporting a recorded `session_id`
with no stream beside it as CAPTURE FAILURE (the invariant
`test_worker_session_observability.py::_session_capture_anomaly` already pinned, now surfaced
where a human sees it). `.github/capsule-pipeline/cap_session_evidence.py` bounds each stream's
size, keeping head and tail and leaving one `evidence:truncated` record naming what went — the
first thing in this design that ever DROPS captured bytes, so it drops them loudly.*

***Files touched:** `modules/loop-pipeline/amplifier_module_loop_pipeline/status_file.py`
(carry `session_id`/`response_text` through the override, including the malformed path);
`modules/pipeline-runner/amplifier_module_pipeline_runner/default_worker.py`
(`_HOOK_MODULE_SOURCES` + the `hooks:` section);
`modules/hooks-pipeline-observability/…/session_events.py` (`PERSISTED_SESSION_EVENTS`);
`modules/loop-agent/amplifier_module_loop_agent/agent_session.py` (`provider:request` payload).
Pinned by `modules/loop-pipeline/tests/test_worker_session_observability.py` section 5 — the
production shape sections 1–4 never covered, a worker that writes its OWN `status.json` — and
`modules/pipeline-runner/tests/test_synthesized_bundle_hooks.py`.*


*Addendum 2 (2026-09-07, worker-axis measurement): **THE SAME CONTRACT WAS DEAD FOR THE
`amplifier-agent` WORKER, FOR A DIFFERENT REASON, AND STAYED DEAD AFTER THE 2026-09-06 FIX
ABOVE.** Measured on node-matrix run `20260907T043835Z`, one fixed `author` node across eight
worker/model variants: rows `aa-anthropic-default` (6.9 min) and `aa-gpt5-medium` (9.9 min) both
PASSed their gate, and both reported no calls, no tokens, no cache ratio and no cost, while
`ca-anthropic-default` — the same node, same prompt bytes, on `coding-agent` — reported 139 calls
/ 6.68M input tokens / 68% cache-read / $11.13 from its own `events.jsonl`. The aa row's session
directory was not missing; it held exactly three records: `session:start`, `orchestrator:complete`,
`session:end`. A worker axis cannot be compared on cost when one side of it has no cost. Two
causes, both structural:*

***1. The persister reached the wrong session.** Addendum 1's fix mounts the persister into the
SPAWNED session. For every worker that IS the spawned session (`loop-agent`, `direct`), that is
the session doing the work. `loop-amplifier-agent` is not: it builds a SECOND
`ModuleCoordinator` from amplifier-agent's own baked-in bundle
(`prepared.create_session`), and every provider and tool event belongs to THAT one. Bundle
composition ends at the adapter session, whose only emissions are the three brackets above.
Fixed in `loop-amplifier-agent._attach_child_session_telemetry`, which registers the SHIPPED
`SessionEventPersister` — same class, same `PERSISTED_SESSION_EVENTS`, same write-time redaction
— onto the hosted session's own registry, so its stream lands at the identical
`<logs>/<node>/sessions/<id>/events.jsonl` path this section already specifies. The dependency
is lazy in both directions, as the seam already is: an absent observability module logs once and
leaves the turn untouched.*

***2. The usage block is on an event this contract does not name — for that worker.** Addendum
1 point 3 added `provider:request`/`provider:response` to the persisted set on the evidence of
`loop-agent`, which emits both itself. `loop-streaming` — the orchestrator inside
amplifier-agent's baked-in bundle — emits `provider:request` and `provider:error` and does not
import `PROVIDER_RESPONSE` at all; its usage rides `content_block:end`, which this section
excludes as UI cadence and which carries the block's full content besides. The usage is not
missing: the PROVIDER MODULE emits it, on its own `llm:response`, in exactly the schema this
section's consumers read (`input_tokens`/`output_tokens`/`cache_read_tokens`/`cache_write_tokens`
plus a `cost_usd` the module computed from its own `_cost.py` price table). So the adapter
registers a TRANSLATION on the hosted session — `llm:response` -> `provider:response`, `usage`
forwarded verbatim, nothing derived — and deliberately NOT in `hooks-pipeline-observability`:
in a `loop-agent` worker BOTH events fire for one call, so a bridge in the shared persister would
DOUBLE every coding-agent row's tokens and cost. `llm:request` is not bridged for the mirror
reason (it would double the call count). The precondition for translating is "this orchestrator
provably does not emit `provider:response`", a fact about the hosted runtime, so the translation
lives where that fact is known.*

***The join key had to move with it.** `status.json`'s `session_id` came from the spawn result —
which, for this worker, names the adapter session: a real id whose stream holds no telemetry, and
which the collector would open in preference to the one that does. The adapter now reports the
hosted session's id in its `orchestrator:complete` `metadata`
(`WORKER_SESSION_ID_METADATA_KEY`), and `backend._session_id_from_spawn_result` prefers it,
falling back to the spawn id for every other worker — unchanged for them. This is observability
ONLY and does not reopen the verdict channel WAVE 5 removed (§35): `_outcome_from_spawn_result`
still reads `status` and nothing else, a recovered Outcome is still `is_explicit=False`, and a
malformed reported id falls back rather than corrupting the key. Known limit, stated rather than
discovered later: a grandchild session (the hosted agent's own `delegate` spawns) has its own
coordinator and is not persisted under the node — the same boundary every other worker has.*

***Files touched:** `modules/loop-amplifier-agent/amplifier_module_loop_amplifier_agent/__init__.py`
(`_attach_child_session_telemetry`, `_resolve_engine_session_id`, `WORKER_SESSION_ID_METADATA_KEY`,
the completion envelope's one metadata key);
`modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py`
(`_session_id_from_spawn_result`). Pinned by
`modules/loop-amplifier-agent/tests/test_child_session_telemetry.py` (real orchestrator, real
shipped persister, the codergen ContextVar set: a stream with ≥1 provider and ≥1 tool event,
usage equal to the provider's own block, exactly one request per call, nothing bridged for a
FAILED call, and the reported id equal to the directory name — on the exception path too) and
`modules/loop-pipeline/tests/test_worker_session_observability.py` section 6.*

### Addendum 3 (2026-09-16, ratified completion-event identity disposition)

The exact C15.5 rule is preserved in `contracts/engine-surface.v2-candidate.md`
(SHA-256 `1d2d90ae022e285208dc109cce8a8faafe02d1bc76187447b890a0f48f219b19`) and
its `ratified` receipt is `contracts/engine-surface.ratification-20260916.md`.
Canonical Attractor §9.6 requires stage observation but assigns no coordinator or
worker identity fields; its surrounding §§4.5, 5.3, and 5.4 remain unchanged.
This is an owned, ratified amendment on that spec-silent observability surface, not
a claim that frozen `contracts/engine-surface.v1.md` already contains the rule.

**§26 compatibility disposition:** the worker reference remains
`Outcome.session_id` and both existing `status.json` writers remain unchanged.
On an outer-engine-produced `pipeline:node_complete`, however, normal
HookRegistry default `session_id` remains the emitting coordinator/host identity;
the `Outcome.session_id` worker reference is emitted only as optional
`worker_session_id`. No completion emitter fabricates either value. `None` omits
the optional worker field, and every other supplied value is preserved without
validation or coercion.

### Addendum 4 (2026-11-13, direct-worker aggregate observations; PR #139)

**Disposition and spec anchor.** This refines the existing §26/§40 backend
observability extension; it is not a new graph feature or an upstream divergence.
Canonical Attractor §§1.4/4.5 delegate the backend behind `String | Outcome`;
the surrounding handler still owns prompt/response files and outcomes. §9.6
permits metrics observers but does not specify provider accounting fields or
delivery guarantees. Its silence alone is not authorization: the need here is
to make an already-emitted worker event reach its existing caller-owned registry.
A consumer wrapper cannot recover an event emitted into no registry, or invent
missing generation measurements. Aggregation, retention and presentation policy
remain outside this engine. Frozen `engine-surface.v1.md`, its C15 audit-trail
and redaction requirements, and the separately ratified C15.5 identity rule are
unchanged.

**Scope correction to Addendum 1's call-boundary wording.** The `llm-direct`
worker already bracketed `unified_llm.generate()`, not each physical provider
request. One generation may contain multiple tool-loop steps. This change labels
that existing granularity rather than changing it or making it uniform with
other workers' event bases:

- `invocation_id` is fresh per direct-worker invocation and correlates its
  request with its terminal observation, including repeated/parallel node visits.
  It is not a physical request id, persistent replay identity or worker session id.
- `usage_basis="unified-llm-total/1"` means one returned generation aggregate.
  Copy `result.total_usage` once; do not add it to its component steps or count
  the event pair as one physical API call. `step_count` counts returned generation
  steps, not retries or every billable operation.
- Usage counters and top-level `cost_usd` retain the supplied values, including
  unknowns and Decimal precision; no normalization or repricing occurs here.
  `cost_coverage` is `unavailable` for an unknown aggregate cost, `complete` when
  every returned step supplies a cost, otherwise `partial` for a supplied
  subtotal. The current client propagates any unknown step cost to an unknown
  aggregate, so it normally emits only `complete` or `unavailable`. These labels
  concern supplied estimates, not complete provider pricing or invoice accuracy.
- Failed/cancelled generation emits `provider:error` with
  `usage_unavailable=True`, not invented zero tokens/cost. Intermediate usage on
  these paths is not returned by `generate`. Request denial skips generation
  and has no terminal measurement. Setup failures before the request are outside
  this pair. The legacy SDK-error `message` is diagnostic-only: retained
  accounting consumers must allowlist fields and exclude it.

**Delivery policy and its cost.** `drive_engine` passes the same effective hooks
to backend, handlers and engine; explicit hooks override coordinator hooks.
Request hooks retain their existing awaited denial/failure semantics. Terminal
observations are non-authoritative: emitter failures cannot replace the worker
result, and work cancellation is re-raised. Each terminal emission runs in an
owned task with a 100 ms asynchronous wait. Timeout requests cancellation without
waiting for cooperation; a shared cap of 64 unfinished observer tasks across
worker instances/clones drops new terminal emissions on saturation. Finished
tasks are reaped and late exceptions retrieved. This avoids unbounded outer
emission tasks and cancellation-resistant emitters holding work indefinitely; it
does not promise complete delivery, process isolation or bounded synchronous I/O.
The cap owns the worker's outer emission tasks, not tasks a registry/receiver
may independently create. Older Core's Rust/Python bridge can leave an inner
callback running after its outer emission is cancelled; a cancellation request
does not establish callback termination or prevent late delivery.

Missing terminal observations are coverage gaps, never evidence of zero spend or
an executed request: correlate the persisted request's `invocation_id` with
terminal observations and retain unmatched requests as unmeasured. Denial, a
crash, timeout and saturation are not distinguishable from the event pair alone.
Timeout/saturation warnings identify the event and invocation; process logs must
be retained if their specific cause matters. No synthetic terminal record or
second session store is fabricated, and an absent registry/session identity still
has the pre-existing missing-seam limits above. A downstream complete-accounting
claim requires receiving/retention qualification, not merely this event surface.

**The actual persistence seam.** The shipped `SessionEventPersister` handler is
async in signature but calls serialization, write-time redaction and file append
synchronously, with no suspension point. Once entered, the observer deadline
cannot interrupt that write, even if it exceeds 100 ms; blocking work can instead
delay the event loop. This does not protect a persister queued behind an earlier
suspending hook: the emission can time out before the persister is entered,
leaving an unmatched request at worker return even if delivery later completes.
Unmatched-request handling therefore remains necessary. Other/custom asynchronous
receivers need their own qualification. Persisted Decimal costs use the existing
JSON `default=str` representation; redaction and payload-withheld markers remain
at the existing write seam, not in the worker.

**Executable assertions.** `modules/loop-pipeline/tests/test_provider_hooks.py`
pins correlation, aggregates, unknown/zero costs, observer faults, cancellation,
the shared cap and late exception retrieval.
`test_worker_session_observability.py::test_direct_worker_real_persister_terminal_observations`
drives the real engine/backend/direct worker/client-generation path into the
shipped persister and redactor through Core's HookRegistry, including a
synchronous write slower than the observation deadline and error/cancellation
records. Its
`test_direct_worker_timeout_before_persister_leaves_unmatched_request` control
pins the earlier-suspending-hook limit without fabricating usage.
`modules/pipeline-runner/tests/test_engine_native_direct_provider.py` pins the
runner's receiving and explicit-hook-precedence paths. These tests refine this
existing extension; they do not amend the frozen contract or qualify all consumers.
The receiving cases also run in the paired runner/engine environment (Core 2.0.1),
separately from the engine's locked Core 1.6.1 environment; their callback
cancellation behavior must not be assumed identical.

---

## 27. `must_write=` Node Attribute — Fail-Closed Artifact Contract

> **This extension adds an artifact-contract enforcement check to the
> engine** (per retry attempt, plus a final post-override backstop).
> It does not conflict with the canonical spec; the spec is silent on
> per-node artifact contracts.  Nodes without `must_write=` are completely
> untouched (opt-in).

### Motivation

The same engine gap has been patched at the graph level repeatedly — every
guard hand-rolled after a live failure:

1. **pm_gate** (`examples/patterns/task-runner.dot`) — the postmortem node
   was observed returning SUCCESS without writing its report; a deterministic
   stub-guard gate now guarantees the file exists.
2. **Verdict gates counting absence as refusal** — in live runs of this
   pattern, a critique node silently ended on plain-text narration without
   writing its critique file; the deterministic verdict gate downstream
   (a grep against the missing file) counted the absence as a refusal, and
   a stall counter killed a run whose tree was ship-quality by direct
   re-verification.
3. **Historical postmortem stubs** — the same "completed without writing"
   shape observed before pm_gate existed.

A box node's contract is often "this file now exists with real content."  The
engine had no way to be told that.  `must_write=` puts the cheapest evidence
check (the artifact exists AND is fresh AND is non-trivial) where every graph
gets it for free, instead of every author rediscovering the trap live.

### What this extension does

A node may declare `must_write=<path>` as a node attribute.  After the handler
returns a non-FAIL outcome, the engine runs a three-axis post-execution check:

1. **Existence:** the file at `<path>` must exist.
2. **Freshness floor (REQUIRED):** `artifact.mtime > node_start_wall`
   (strictly greater than; `time.time()` snapshot taken immediately before the
   handler runs).  A pre-planted file whose mtime predates OR equals the node
   start time FAILS even if it has content — presence alone is exactly the hole
   this contract closes.  The equality case is rejected explicitly: an
   adversary (or a coarse-resolution filesystem) can set an artifact's mtime
   via `os.utime` to match the recorded start time, bypassing a `>=` check.
3. **Non-trivial:** the artifact must contain at least one non-whitespace byte.
   An empty file or a whitespace-only file does not satisfy the contract.

The check runs in two places:

1. **Per-attempt, inside the retry ladder** (`execute_with_retry`): a
   completed attempt (SUCCESS / PARTIAL_SUCCESS) that violates the contract
   consumes a retry attempt exactly like a RETRY outcome — the same shape as
   the fail-closed goal-gate verdict retries (§25).  When attempts are
   exhausted, the violation becomes a loud FAIL with a clear
   `failure_reason` naming the violated axis, and the node routes through
   its normal failure edges (`retry_target`, `condition="outcome=fail"`
   edges, etc.).
2. **As the engine's final backstop, after all outcome overrides**: the same
   check runs again AFTER the `auto_status` promotion and the
   `continue_on_fail` override, so no override can convert an
   artifact-contract violation into a silent success.

If the handler already returned FAIL, the check does not run (no
double-wrapping of failure reasons).

### Path resolution (DESIGN DECISION)

`must_write=` paths follow the same resolution rule as `requires=`:

- **Absolute paths** are used as-is.
- **Relative paths** are resolved against `context.target_dir` if set,
  falling back to `os.getcwd()`.

The task-runner invocation sets `--cwd <target_repo>` and `--param
target_dir=<target_repo>`, so `.ai/postmortem/report.md` in a postmortem node
resolves to `<target_repo>/.ai/postmortem/report.md` — which is the right
place.  Pipeline authors must document which cwd is the anchor in their graph's
invocation comments to avoid the environment-lies class at the contract layer.

### Non-trivial semantics (DESIGN DECISION)

"Non-trivial" means: `content.strip()` is non-empty (at least one
non-whitespace byte).  This is the floor.  Quality (schema, verdict
structure, minimum size) is NOT validated — that remains graph policy.

### Interaction with retries, goal_gate, and continue_on_fail

- **Retries:** a `must_write=` violation **respects `max_retries`** — and the
  mechanism is worth stating precisely, because a plain FAIL outcome is
  *never* re-attempted by `max_retries` in this engine (the retry ladder
  retries only RETRY outcomes and retryable exceptions; see spec §3.5).  The
  contract is therefore checked **per-attempt inside `execute_with_retry()`**:
  a completed attempt (SUCCESS / PARTIAL_SUCCESS) that violates the contract
  consumes a retry attempt exactly like a RETRY outcome, mirroring the
  fail-closed goal-gate verdict retries (§25).  A no-write completion is
  precisely the flaky-failure class where an in-place retry helps —
  re-invoking the handler gives it another chance to produce the artifact.
  With `max_retries=N`, a never-writes node invokes its handler exactly
  `1 + N` times before failing.  When attempts are exhausted, the violation
  becomes a loud FAIL that routes through the node's normal failure edges —
  `retry_target` and `condition="outcome=fail"` graph-routing retries work
  as usual.  `allow_partial=true` does **not** soften the exhausted FAIL to
  PARTIAL_SUCCESS (fail-closed).  This holds on **both** exhaustion paths:
  the completed-attempt path (SUCCESS/PARTIAL_SUCCESS attempts that never
  produced the artifact) AND the RETRY-exhaustion path, where the ladder
  would otherwise manufacture a `PARTIAL_SUCCESS("Retries exhausted,
  partial accepted")` verdict — that manufactured verdict is checked
  against the artifact contract before it is returned.  Retries exhausted
  + `allow_partial` + no artifact is a loud FAIL: no artifact means there
  is nothing to accept partially.
- **SKIPPED (DESIGN DECISION):** SKIPPED means the node did not execute,
  and the artifact contract applies only to **completed executions** — a
  SKIPPED outcome passes through the check unconverted, in both the retry
  ladder and the engine's final backstop.  A legitimately-skipped
  `must_write=` node (runs_on mismatch, failed dependencies, handler-side
  skip) is NOT converted to FAIL for lacking an artifact it was never asked
  to produce.  The one deliberate asymmetry: `auto_status=true` promotion
  (SKIPPED → SUCCESS) runs BEFORE the final backstop, so a promoted node
  counts as a completed execution and the contract applies to it — a node
  that ran, wrote no status, and wrote no artifact is exactly the
  narration-without-artifact class this contract exists to catch.
- **goal_gate:** the FAIL outcome returned by the must_write check has
  `is_explicit=False` (the node never asserted a verdict; the engine forced
  the FAIL).  A `goal_gate=true` node whose must_write check fires cannot
  satisfy its own gate — correct, since it produced no artifact.
- **continue_on_fail:** a `must_write=` FAIL is **non-overridable**.
  `continue_on_fail=true` does NOT suppress it.  The guarantee is by
  **ordering**, not a flag: the engine runs the must_write check as the
  FINAL backstop, after the `auto_status` promotion and the
  `continue_on_fail` override, so any non-FAIL outcome that reaches the end
  of node processing without a fresh, non-trivial artifact is failed there.
  This also covers the adjacent side door: a must_write node whose handler
  FAILED for its own reasons and whose artifact was never written cannot be
  resurrected to SUCCESS by `continue_on_fail=true` — the backstop re-checks
  the artifact contract after the override and fails the node.  A pipeline
  author cannot accidentally (or intentionally) void the artifact contract
  by adding `continue_on_fail=true` to a must_write node.

### Residual: delayed-replant window

The mtime-floor alone leaves a narrow window where an external process writes
a content-bearing file after node start but before the check runs, and the
node's own session never wrote.  **Session attribution** — correlating the
write to this node's `session_id` — is the preferred closing mechanism: it
retires the sibling-plant class entirely (a sibling node pre-writing another
node's declared artifact inside the window).  The mtime floor
is the minimum shipped here; session attribution is deferred.  The test
suite (`test_case4_delayed_replant_informational`) documents this residual
honestly: a delayed replant passes under the mtime-only implementation, by
design and on the record.

### Exemplar adoption

`examples/patterns/task-runner.dot` postmortem node declares
`must_write=".ai/postmortem/report.md"` as the first consumer.  The
`pm_gate` guard remains in place until the contract is live-proven; it is
not removed in this change (per the task's non-goal).

### Guard retirement inventory

What this contract retires, and when — honest on both halves:

- **Already retired by the freshness floor (shipped here):** guard glue that
  exists only to wipe STALE prior-round artifacts before a node re-executes.
  When a node is visited again on a graph cycle, a fresh `node_start_wall`
  is recorded for that execution — a file left over from a previous round
  has an older mtime and cannot satisfy this round's contract.
- **Retires when session attribution lands (deferred):** guard glue against
  SIBLING PLANTS — one node pre-writing another node's declared artifact
  during the delayed-replant window.  The mtime floor cannot distinguish
  that write from the node's own.
- **Retires only after the contract is live-proven:** the **pm_gate stub**
  in `examples/patterns/task-runner.dot` — subsumed by the postmortem
  node's own fail-closed artifact contract (`must_write=` is declared on
  that node in this change, but the deterministic guard is deliberately
  kept; see Exemplar adoption).

**What does NOT retire:**

- **Verdict parsing stays graph policy.**  A write-first skeleton ending
  `VERDICT: PENDING` passes every `must_write=` axis (fresh, authored,
  non-trivial) yet carries no shippable verdict — the task-runner's anchored
  `^VERDICT:` grep still refuses it.  Presence and quality are separate
  contracts by design: `must_write=` moves the presence half into the
  engine; the quality half (anchored verdict parsing, consensus, stall
  counting) remains graph policy forever.

### Backward-compatibility inventory

All existing pipelines are unaffected: the check is opt-in.  No existing node
in the shipped examples declares `must_write=`; the DOT parser already passes
unknown attributes through to `node.attrs` unchanged.  The only new behavior
is for nodes that explicitly add the attribute.

### Files touched

- `modules/loop-pipeline/amplifier_module_loop_pipeline/must_write.py` —
  `check_must_write(node, outcome, node_start_wall, context)`: the shared
  contract check (new module, so `engine` and `retry` can both use it
  without a circular import).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/retry.py` —
  per-attempt check inside `execute_with_retry()`: a completed attempt that
  violates the contract consumes a retry attempt like a RETRY outcome;
  exhaustion returns the loud FAIL (`allow_partial` does not soften it).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/engine.py` —
  `node_start_wall = time.time()` recorded before handler execution;
  `_check_must_write` delegates to the shared check and runs as the FINAL
  backstop (Step 2.7, after the auto_status and continue_on_fail overrides).
- `specs/EXTENSIONS.md` — this entry.
- `examples/patterns/task-runner.dot` — postmortem node gains
  `must_write=".ai/postmortem/report.md"` (exemplar adoption).
- `modules/loop-pipeline/tests/test_engine_must_write.py` — unit tests for
  the adversarial battery cases, relative-path resolution, non-trivial
  semantics, retry semantics (`1 + max_retries` handler invocations,
  retry-then-write success, allow_partial and continue_on_fail
  interactions), backward compat, and the council-amendment battery
  (RETRY-exhaustion manufactured-verdict veto both directions, SKIPPED
  pass-through both levels, auto_status-promotion asymmetry).
- `modules/loop-pipeline/tests/test_retry.py` — exhaustion telemetry truth:
  the `pipeline:stage_failed` event's `final_status` always matches the
  returned outcome (string `allow_partial="false"`, partial acceptance,
  and must_write-vetoed partial).
- `docs/CONTRACTS.md`, `docs/DOT-SYNTAX.md`, `docs/DOT-AUTHORING-GUIDE.md`,
  `context/engine-semantics.md` — retry-ladder truth stated where
  `max_retries` is glossed (the ladder retries RETRY outcomes, retryable
  exceptions, and must_write violations; a plain FAIL is never retried in
  place), plus the continue_on_fail behavior-change sentence.
- `docs/reports/2026-02-20-nlspec-dod-gap-analysis.md` — dated errata note
  for the §11.5 "retried on RETRY or FAIL outcomes | PASS" row.

### 27.1 Freshness-floor granularity correction (2026-09-06, issue #67)

**The defect.** The freshness floor above was implemented as
`stat.st_mtime <= node_start_wall` — comparing a filesystem-stamped mtime
against a `time.time()` snapshot. Those two clocks do not share a
resolution. `time.time()` is fine-grained; several real filesystems stamp
**whole seconds** (ext2, vfat, HFS+, NFSv2, and a number of
container/network mounts). On such a host a file written *milliseconds
after* the node started is stamped *before* `node_start_wall`, and the
floor reaches the exact opposite of the truth:

```
node_start_wall = 1000.4      (time.time(), fine-grained)
artifact written  1000.6      (genuinely, by this node execution)
mtime stamped as  1000.0      (1-second-granularity filesystem)
1000.0 <= 1000.4              -> "planted before node start"  # WRONG
```

The node did its work and is failed for it. The failure is
**nondeterministic** — it fires only when `node_start_wall` is sampled
late enough within the filesystem's tick — which is how it surfaced: not
as a reproducible bug report but as a flaky test pool on `main`
(issue #67, ~10 tests, 8–10 failing per run, confined to
`test_engine_must_write.py` and `test_status_file_contract.py`).

**The correction.** Both floors now evaluate through
`amplifier_module_loop_pipeline.freshness.wrote_after_node_start`, which
is the same strictly-greater-than test lowered by the resolution the
mtime **itself evidences** (a stamp landing on an exact multiple of some
unit is evidence its source cannot resolve finer than that unit), capped
at one second and floored at one millisecond.

**What it costs, stated plainly:**

- On a fine-grained filesystem (ext4/xfs/btrfs/tmpfs — the common case and
  CI's) the derived granularity is `0.0` and the comparison is
  byte-for-byte the original. Nothing changes.
- Exact equality is **never** tolerated, whatever granularity is
  evidenced. A coarse stamp is a floor of the real write time, so it lands
  strictly below a mid-tick `node_start_wall`, never on it; granting
  equality would forgive nothing real while reopening the
  `os.utime`-to-exact-start bypass this section reasons about.
- On a whole-second filesystem, a file planted up to one second before
  node start can now pass a floor it would previously have failed. That
  window is the filesystem's own uncertainty: on such a host the engine
  genuinely cannot distinguish "written 200ms before the node started"
  from "written 200ms after", and failing every honest node is the worse
  of the two errors.
- A source with non-power-of-ten quantisation (a jiffy-quantised clock at
  `CONFIG_HZ=250`, stamping multiples of 4ms) is only partially covered —
  the derivation reads it as 1ms, leaving a ~3ms residual. No such host
  has been observed for this failure; covering it would be speculative.

**Compatibility:** additive and behavior-preserving wherever the mtime
source is fine-grained. `must_write=` and the `status.json` read side keep
their documented semantics; only the resolution mismatch is corrected.

**Files touched:**

- `modules/loop-pipeline/amplifier_module_loop_pipeline/freshness.py` — new;
  the granularity derivation and the shared comparison.
- `modules/loop-pipeline/amplifier_module_loop_pipeline/must_write.py` — the
  §27 floor now calls it.
- `modules/loop-pipeline/amplifier_module_loop_pipeline/status_file.py` — the
  §41 floor now calls it (see §41's cross-reference).
- `modules/loop-pipeline/tests/test_coarse_mtime_freshness.py` — new;
  deterministic on every host (it stamps via `os.utime` exactly what a
  1-second-granularity filesystem would stamp), covering both call sites
  and both directions (tolerance granted / anti-planting preserved).
- `modules/loop-pipeline/tests/conftest.py` — `requires_subsecond_mtime`
  fixture: the two tests that assert a *sub-second* planted-vs-written
  distinction skip, with a named reason, on a host whose filesystem cannot
  resolve it. On every fine-grained filesystem the fixture is a no-op.

---

## 28. Run Provenance Stamping in `manifest.json`

**What:** `manifest.json` (written by the engine at run-directory creation, Spec §5.6) now
includes two additional provenance fields:

```json
{
  "graph_name": "...",
  "goal": "...",
  "start_time": "2026-08-03T00:00:00+00:00",
  "node_count": 3,
  "edge_count": 2,
  "engine_version": "0.1.0",
  "engine_commit": "abc1234..."
}
```

- `engine_version` — the `amplifier-module-loop-pipeline` package version string from
  `importlib.metadata`.  Today this is the static `pyproject.toml` value (`"0.1.0"`);
  it becomes discriminating when the package adopts release tags.
- `engine_commit` — the resolved git commit hash from PEP 610 `direct_url.json`, written
  by uv for git installs.  For editable/dev installs where `direct_url.json` is absent or
  carries no commit, the value is `"unknown"` — stamped honestly rather than guessed.

The standalone runner augments the manifest after each engine run, including a
failed run, with `runner_version`, `runner_commit`, and `provider` fields. Runner
version and commit use the same install-time metadata / PEP 610 mechanism and use
`"unknown"` when that identity is unavailable. `provider` is the runner API/CLI
selection (DOT node-level provider attributes remain the routing authority). One
writer per field — no races.

**Why:** Incident 2026-07-28: the run directory could not self-describe what code produced
it.  The incident analysis had to reconstruct engine identity from install history.  In a
fast-moving repo, "which engine produced this run?" is the first triage question; this
extension makes the run directory answer it durably.  Any cross-run comparison tooling
likewise needs per-run code provenance to be meaningful.

**Honesty contract:** `"unknown"` is the correct value when identity cannot be determined
from install-time metadata without fabricating.  A fabricated provenance field is worse
than an honest gap — stamp `"unknown"` over guessing.

**Compatibility:** Fully backward-compatible.  The five legacy fields (`graph_name`, `goal`,
`start_time`, `node_count`, `edge_count`) are unchanged.  The new fields are additive.
Existing manifest consumers (dashboards, tests reading `manifest.json`) continue to work.

**Runner-engine compatibility assertion:** The `pipeline-runner` package now includes a
startup compatibility assertion (`compat.py`) that checks for required engine symbols before
any node runs.  The chosen shape is a compat-assert (not a pinned dep or single-package
collapse) — see `compat.py` for the tradeoff rationale and the `amplifier-foundation @main`
deferral note.

---

## 29. `feedback_from=` Node Attribute — Feedback Accumulation Contract

> **This extension is NOT in the canonical attractor spec.** The canonical spec has no
> feedback-accumulation vocabulary. This extension should be proposed upstream: the mathematical
> heart of the attractor (retry-with-accumulated-critique is descent, not re-flip) is a spec-level
> claim that deserves a spec-level mechanism. Until then, this extension documents the behavior here.
>
> **depends-on:** none
>
> **upstream action:** declining, reason: `strongdm/attractor` has had no commits since
> 2026-03-17, has issues disabled, and its own open community spec-correction PRs (#9, #10)
> have sat unmerged for 4+ months — filing there would not land. The divergence is tracked
> here instead.

**What:** A node may declare `feedback_from="<critic_node_id>"` to establish an engine-enforced
feedback accumulation contract. On every `loop_restart` edge traversal, the engine:

1. Reads the named critic node's output from the just-completed iteration's `node_outcomes` (BEFORE
   clearing them).
2. Prepends an iteration label: `"Iteration N critique: <text>"`.
3. Appends the labeled entry to an accumulated channel stored in context under the internal key
   `feedback.channel.<target_node_id>` (e.g. `feedback.channel.generate` for a node named
   `generate`). Each target node gets its own channel key, preventing feedback leakage when multiple
   generator nodes each declare a different critic in the same pipeline.
4. Trims the channel to at most `MAX_CRITIQUES = 5` entries (oldest-first drop — the curation bound).
5. Composes the channel into a newline-joined string and writes it to the **plain** context key
   `prior_critiques_<target_node_id>` (e.g. `prior_critiques_generate`), making it immediately
   available for `$prior_critiques_<target_node_id>` substitution (e.g. `$prior_critiques_generate`)
   in `prompt` attributes on the next iteration. **Delivery is guaranteed:** if the target's prompt
   does not reference the placeholder, the codergen handler appends a labeled critique-history block
   automatically before variable expansion (`feedback.py:ensure_feedback_placeholder()`). The
   placeholder controls WHERE the history appears, never WHETHER it appears — forgetting it cannot
   silently sever the feedback loop.
6. Writes the accumulated channel to a durable artifact at
   `<logs_root>/feedback/<target_node_id>.md`, overwriting it each restart so it always reflects the
   current window.

The critic node's output is resolved in this order: `context_updates["tool.output"]` (full stdout of
a tool node) → `context_updates["tool.last_line"]` → `outcome.notes` (codergen summary) →
`outcome.failure_reason` (if the critic itself failed — still informative feedback).

**Why:** The mathematical heart of the attractor is descent: a retry without critique of the prior
attempt is a coin re-flip (same distribution, new sample); a retry with accumulated critique is
descent. Before this extension, that load-bearing behavior hung on prose: the generator node's prompt
said "check `.ai/feedback/` for prior guidance" — invisible to the engine, unverifiable at run time,
silently lost when a prompt was edited, and dependent on the model choosing to comply every iteration.
One bad day — the exact perturbation the basin exists to absorb — and the loop degraded into an
infinite re-flip with a nicer name, indistinguishable from convergence until the budget died.

`feedback_from=` converts every retry loop from hoping into descending. Whether feedback reaches the
next iteration is now a property of the graph structure, not of model obedience on a given day.

**Curation / token discipline:** The channel is bounded to `MAX_CRITIQUES = 5` entries; each entry
is truncated to `MAX_CRITIQUE_CHARS = 500` characters with a `[…truncated]` suffix. Token cost per
iteration: at most `5 × 500 = 2 500` characters of injected critique — well within typical prompt
budgets. The critique node itself is the primary curator: pipeline authors write the critique node's
prompt to emit a single highest-leverage observation per iteration (the "Pyramid Summary" pattern in
`convergence-factory.dot`). The window bound is a safety net, not the primary curation mechanism.
An unbounded append channel becomes a stagnation attractor — early wrong ideas crowd out corrections;
accumulated critique becomes context poisoning. The bound prevents this.

**Injection carrier:** `prior_critiques_<target_node_id>` (e.g. `prior_critiques_generate`) is a
**plain** (non-dotted) context key. The substitution machinery
(`handlers/codergen.py:_expand_variables`, P7 block) expands only plain keys from context in `prompt`
attributes. Dotted keys (e.g. `feedback.channel.<node_id>`) work in `tool_command` but NOT in prompts
— `context/engine-semantics.md §4`. The internal accumulation channel uses the dotted key
`feedback.channel.<target_node_id>` precisely to avoid prompt expansion; the injected key
`prior_critiques_<target_node_id>` is plain precisely to enable it. Pipeline authors MAY reference
`$prior_critiques_<target_node_id>` in their `prompt` attribute — e.g. `$prior_critiques_generate`
for a node whose `id` is `generate` — to control placement. When the placeholder is absent, the
codergen handler appends a labeled block carrying it before expansion, so the same substitution
path delivers the history either way (declaring `feedback_from=` is sufficient on its own).

**Timing contract:** `collect_and_inject_feedback()` (`feedback.py`) is called at `loop_restart`
time, AFTER the critic node has completed (its output is in `node_outcomes`) and BEFORE
`node_outcomes.clear()` erases it. The injected `prior_critiques_<target_node_id>` key survives the
restart because `context_updates` are intentionally left untouched by the loop_restart block
(`engine.py` Step 6 comment). This is the natural carrier: feedback is another context write that the
restart intentionally preserves.

**Attribute placement:** `feedback_from=` is declared on the **target node** (the generator), not
on the loop_restart edge. This makes the dependency explicit in the graph: the generator node
declares which critic it listens to. Multiple target nodes can each declare different critics.

**Backward compatibility:** Fully opt-in. Nodes without `feedback_from=` are completely untouched —
zero change in behavior. The file-based `.ai/feedback/` convention used by existing pipelines
continues to work. The engine channel is additive: pipelines can use both simultaneously.

**Walk-upstream note:** The canonical spec has no feedback-accumulation vocabulary. This extension
should be proposed upstream: "feedback must accumulate across iterations" is a spec-level claim about
what makes iteration a descent rather than a re-flip. The `attractor lint` tool can grow a
topological rule: "outer loop without a `feedback_from=` channel on any generator node" — a
statically checkable warning that a loop may be re-flipping rather than descending.

**Implementation locations:**
- `amplifier_module_loop_pipeline/feedback.py` — `collect_and_inject_feedback()`, the collection
  and injection logic, and `ensure_feedback_placeholder()`, the prompt-side delivery guarantee
  (analogous to `must_write.py`)
- `handlers/codergen.py: execute() step 1` — calls `ensure_feedback_placeholder()` on the raw
  prompt before variable expansion
- `engine.py: run() Step 6 (loop_restart)` — calls `collect_and_inject_feedback()` BEFORE
  `node_outcomes.clear()`, then continues with the existing restart sequence
- `modules/loop-pipeline/tests/test_feedback_mechanism.py` — unit + integration tests
- `examples/patterns/convergence-factory.dot` — canonical exemplar declaring the contract

**Constants (tunables in `feedback.py`):**
- `MAX_CRITIQUES = 5` — maximum channel depth (oldest-first drop when exceeded)
- `MAX_CRITIQUE_CHARS = 500` — per-entry character cap (truncated with `[…truncated]`)
- `PRIOR_CRITIQUES_KEY_PREFIX = "prior_critiques_"` — prefix for the per-target plain injection key
  (canonical; full key = `PRIOR_CRITIQUES_KEY_PREFIX + node_id`, e.g. `"prior_critiques_generate"`)
- `_CHANNEL_KEY_PREFIX = "feedback.channel."` — prefix for the per-target internal dotted key
  (canonical; full key = `_CHANNEL_KEY_PREFIX + node_id`, e.g. `"feedback.channel.generate"`)
- `PRIOR_CRITIQUES_KEY = "prior_critiques"` — the unscoped key name from the initial design.
  Never written by the engine; retained so tests can assert it is never written (regression
  guard for per-target scoping)
- `_CHANNEL_KEY = "feedback.channel"` — the unscoped channel name; same never-written guard

**Spec-intended alternative (teach this first for new pipelines):** the pattern this extension's
own "Why" section describes as the pre-existing fallback — the generator's prompt reads the
critic's prior output back from a durable artifact — is directly authorable with canonical
vocabulary alone (a `shape=box` prompt plus ordinary loop_restart edges), no engine-enforced
channel required. Worked example:

```dot
critique  [shape=box, prompt="Review the draft at .ai/draft.md. Write your critique to .ai/feedback/critique.md, overwriting any prior content."]
generate  [shape=box, prompt="Read .ai/feedback/critique.md if it exists and address it. Write the revised draft to .ai/draft.md."]

critique -> generate [label="loop_restart", condition="outcome=fail"]
```

This composes with `fidelity=full` continuity (§12) for free — the generator's own prior-turn
messages already carry the critique in-thread — and needs nothing beyond what canonical already
defines. What it does NOT get for free is exactly what motivated §29: guaranteed delivery (a
prompt edit can silently sever the loop), curation (unbounded file growth vs. the 5-entry/
500-char bound), and per-target isolation when multiple generators share one critic.

> **Disposition note (dated 2026-08-29, maintainer ruling, Lane F extensions-undo audit —
> DEMOTE):** Usage census (four repos, `.dot` files only): **amplifier-bundle-dot-runner** —
> zero shipped/example graphs (this repo ships none outside `feedback.py`/`codergen.py`/
> `checkpoint.py`/`engine.py` and `tests/test_feedback_mechanism.py`).
> **amplifier-bundle-attractor** — real, heavy production usage: 16 occurrences across 4
> files, two of them CI-gating capsule pipelines (`.github/capsule-pipeline/capsule.dot`,
> `.github/capsule-pipeline/feature-capsule.dot`) plus the canonical exemplar
> (`examples/patterns/convergence-factory.dot`) and a live-proof fixture
> (`examples/pipelines/practical/evidence/feedback-convergence-2026-08-04/feedback-live.dot`).
> **amplifier-resolver-dot-graph** — 3 occurrences in 1 shipped subgraph
> (`pipelines/subgraphs/goal_convergence_core.dot`). **amplifier-resolve** — zero. This
> matches the ruling's own expectation: the mechanism is genuinely load-bearing — it gates
> every PR in the attractor repo via `capsule.dot`/`feature-capsule.dot`. Disposition:
> **DEMOTE, not BACK-OUT.** No code change; the engine-enforced channel remains fully available
> and is the right choice for any pipeline that needs guaranteed delivery, curation, or
> per-target isolation. This entry's teaching order flips so the plain-prompt/artifact-read
> pattern above is what a new pipeline author sees first; `feedback_from=` is retained,
> documented second, as the hardening step a loop graduates to once the informal convention
> proves load-bearing (exactly attractor's own capsule pipelines' history, per this entry's
> original "Why").

> **Status update (2026-08-30, maintainer ruling, branch `feat/extensions-rip-3` --
> supersedes the 2026-08-29 DEMOTE above): status: REMOVED.** `feedback_from=` is
> DELETED: `feedback.py` (`collect_and_inject_feedback`/`ensure_feedback_placeholder`)
> is removed outright, along with its call sites in `engine.py`'s loop_restart step and
> `handlers/codergen.py`. One-line migration: file-mediated feedback -- the critique
> node writes `.ai/feedback/<name>.md`, the generator's own prompt reads it back (the
> worked example already shown above in this entry, now the ONLY supported form).
> `tests/test_feedback_mechanism.py` is deleted with the mechanism. `attractor lint`
> gains ATTR-LINT-001 (ERROR, one release) naming the migration pattern. See
> `MIGRATION.md`.

---

## 30. Ledger Entry for PR #120's Observability Trio: `attempt_count`, Generalized `failed_step`, `cycle_index`, `emit_node_events`, Exception-Driven `stage_retrying`, and `_branch_id` Scoping

> **This is a ledger entry, not new work.** PR #120 (commit `fb9fbe5`, "epic #371 observability
> trio") shipped the contract additions described below without a corresponding entry in this
> file, in violation of `PRINCIPLES.md`'s requirement that "new event contracts \u2026 [require you to]
> add or update a spec extension document in the same PR that lands the implementation.
> Implementation without a corresponding spec note is debt." The gap was found in an independent
> post-merge review; none of the behavior below is new, and nothing is broken \u2014 this entry pays
> down the documentation debt for work that already shipped. Credit for the implementation
> belongs to PR #120 (Ken Chau); this entry is written after the fact, by a reviewer, to close
> the gap the original PR left open.

### What shipped

**1. `Outcome.attempt_count: int | None`** \u2014 the real, 1-indexed attempt count consumed by the
retry ladder. `None` when the outcome never entered the ladder (e.g. the engine's `must_write=`
final backstop, or subgraph/branch execution, which has no retry policy of its own).

- `outcome.py:97` \u2014 field declaration; docstring at `outcome.py:89-96` states the `None` case
  precisely and notes SKIPPED outcomes ARE included (they pass through the ladder without
  looping within it).
- `retry.py` \u2014 populated on every return path of `execute_with_retry()`: the exception-FAIL
  paths (`retry.py:238`, `:263`), the must_write-clean success path (`:277`), the
  must_write-exhaustion FAIL (`:307`), the plain-FAIL return (`:312`), the SKIPPED return
  (`:329`), the manufactured PARTIAL_SUCCESS on retries-exhausted (`:369`), and the manufactured
  FAIL on retries-exhausted (`:387`).
- `engine.py:742` \u2014 surfaced on the `pipeline:node_complete` event as `"attempt": outcome.attempt_count or 1`
  (falls back to `1` for outcomes that never entered the ladder, e.g. the `requires=` skip
  backstop). This is distinct from the pre-existing `"attempt": 1` at `engine.py:510`
  emitted on `pipeline:node_start`, which is a within-handler retry counter kept for backward
  compatibility \u2014 the two fields are not the same signal and consumers should not conflate them.
- `engine.py:615-700` \u2014 the two `Outcome` reconstruction sites (`auto_status` promotion and
  `continue_on_fail` override) carry `attempt_count` (and `failed_step`) forward field-by-field
  instead of dropping them; the reconstructed `Outcome` otherwise resets `is_explicit` to its
  default so a masked/overridden result cannot silently satisfy a `goal_gate=true` node's gate
  (see \u00a725).

**2. `failed_step` generalized from `ToolHandler`-only to `CodergenHandler`.** Previously the
structured `failed_step` payload (\u00a725's backward-compat inventory footnote; originally "Issue 10
/ analog of WS-4 Sub-fix C") was populated only by `handlers/tool.py`. `handlers/codergen.py` now
populates it too, on both its failure paths, with an LLM-appropriate shape:

```
{"prompt": <first 500 chars>, "response_tail": <last 2000 chars, "" not None>, "error": <str>}
```

capped at 8192 total bytes (`_TOTAL_CAP_BYTES`, `codergen.py:268`); when the encoded payload
exceeds the cap, `response_tail` is dropped first and replaced with
`"verification_gap": {"log_filtered": True}` (`codergen.py:299-302`), mirroring `ToolHandler`'s
truncation-marker convention. `response_tail` is always a string, never `None`, matching
`ToolHandler`'s `stdout_tail`/`stderr_tail` convention (`outcome.py:82-83`).

- `handlers/codergen.py:163-172` \u2014 exception path: `_build_failed_step(prompt=prompt,
  response_text=None, error=str(e))`.
- `handlers/codergen.py:206-215` \u2014 goal-gate verdict-recovery path: when `_parse_outcome`
  returns FAIL and no `failed_step` is already set, attaches the same shape with the actual
  `response_text` captured.
- `handlers/codergen.py:271-304` \u2014 `_build_failed_step()`, the shared builder and truncation
  logic for both call sites.

**3. `cycle_index` (0-based)** on manager-loop and pipeline subgraph-completion records, giving
both handlers a common field name for "which repetition" without requiring a consumer to know
each handler's own on-disk numbering convention:

- `handlers/manager_loop.py:417-427` \u2014 `_subgraph_runs` entries gain `"cycle_index": cycle - 1`
  (the handler's own `cycle` counter is 1-based; the on-disk `{manager_node_id}_cycle_{cycle}`
  naming is unchanged).
- `handlers/pipeline.py:315-323` \u2014 the analogous subgraph-completion record gains
  `"cycle_index": _inv`, already 0-based on that path; on-disk `subgraph_{node.id}` /
  `subgraph_{node.id}__iter{N}` naming is unchanged.

**4. `run_subgraph(..., emit_node_events: bool = True)`** \u2014 a new public keyword-only parameter
on `PipelineEngine.run_subgraph()` (`engine.py:933-938`). Previously `run_subgraph()` emitted no
`pipeline:node_start` / `pipeline:node_complete` events at all, leaving `ManagerLoopHandler`'s
in-graph subgraph path (and any other direct caller) entirely dark. `run_subgraph()` now emits
both events for every node it executes, by default. `ParallelHandler` passes
`emit_node_events=False` for its branch engines (`handlers/parallel.py:169,175`) because it
already emits the equivalent events itself, tagged `via_parallel=True`; without the opt-out,
branch nodes would double-count in the timeline.

This parameter replaces a private `_suppress_subgraph_node_events` setattr flag from an earlier
iteration of the same change \u2014 the setattr approach required external code to mutate engine
state and save/restore it around a shared instance. The keyword-only parameter is the one
behavior-affecting piece of this ledger entry: **the default changed from "emits nothing" to
"emits by default,"** which is new signal for any consumer already listening to
`pipeline:node_start`/`pipeline:node_complete` on an engine whose graph contains subgraph or
manager-loop nodes. Existing callers passing only `(start_node_id, context=...)` are unaffected
by the parameter's addition, and the wire shape of the emitted events matches the top-level
`run()` loop's node events (retry-ladder-only fields such as `attempt` fall back to `1`, since
`run_subgraph()` has no retry policy of its own).

**5. `pipeline:stage_retrying` on exception-driven retries.** Before this change, `retry.py` only
emitted `PIPELINE_STAGE_RETRYING` for a RETRY-status outcome or a `must_write=` violation
(`retry.py:290-297`, `:342-349`); an exception raised by the handler itself retried silently.
`retry.py:246-256` adds the same emission on the exception path, with `"reason":
f"exception:{type(e).__name__}"` so a consumer can distinguish an exception-driven retry from a
status-driven one. The event only fires when `attempt < policy.max_attempts` (i.e. another
attempt will actually happen) \u2014 an exhausted exception path returns FAIL directly, as before.

**6. `_branch_id` scoping conventions** for child-engine event disambiguation, used consistently
by both nested-execution handlers:

- `handlers/manager_loop.py:379-382` \u2014 `cycle:{manager_node_id}:{cycle}`, prefixed with the
  parent's own `_branch_id` (if any) via `>` so nesting under a parallel branch stays
  disambiguated.
- `handlers/pipeline.py:258-262` \u2014 `subgraph:{node.id}`, same parent-prefixing convention.

Both sites set `child_engine._branch_id` directly (an attribute read by `_emit`, not a new public
API) rather than threading a new constructor parameter through; this is consistent with how the
existing `ParallelHandler` branch tagging already worked and does not change any wire shape by
itself \u2014 it only prevents concurrent child-engine events (folder subgraphs under parallel
fan-out, nested manager-loop cycles) from being ambiguous about their source.

### Compatibility

**Additive on the wire.** No existing `status.json` / `pipeline:*` event field was removed or
renamed. `Outcome.attempt_count` is a new dataclass field with a `None` default; existing
`Outcome(...)` call sites that do not pass it are unaffected. `"attempt"` on
`pipeline:node_complete`, `"cycle_index"` on the two subgraph-completion records, and the
generalized `failed_step` on `CodergenHandler` failures are all new keys in existing dict
payloads \u2014 a consumer that does not read them sees no change. `pipeline:stage_retrying` on
exception-driven retries is a new *occasion* to emit an existing event with its existing shape,
not a new field.

**One behavior-affecting change: `run_subgraph()`'s default.** Everything else in this entry is
purely additive (new fields on outcomes/events a consumer must opt into reading). The
`emit_node_events` default is different in kind: it changes what a *silent* method now does by
default \u2014 emitting `pipeline:node_start`/`pipeline:node_complete` for every subgraph node where
it previously emitted nothing. A consumer that hooks pipeline events on an engine driving a graph
with subgraph or manager-loop nodes will now see node events for that nested execution that it
did not see before. Any direct caller of `run_subgraph()` that needs the old silent behavior
should pass `emit_node_events=False` explicitly, as `ParallelHandler` does for its branch
engines.

### Implementation locations

- `modules/loop-pipeline/amplifier_module_loop_pipeline/outcome.py` \u2014 `attempt_count` field
  (line 97).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/retry.py` \u2014 `attempt_count` set on every
  return path; exception-driven `pipeline:stage_retrying` emission.
- `modules/loop-pipeline/amplifier_module_loop_pipeline/engine.py` \u2014 `"attempt"` on
  `pipeline:node_complete` (main loop and `run_subgraph()`); `attempt_count`/`failed_step`
  carried through the `auto_status` and `continue_on_fail` `Outcome` reconstructions;
  `run_subgraph(..., emit_node_events: bool = True)` and its node-event emission.
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/codergen.py` \u2014 generalized
  `failed_step` (`_build_failed_step()` and its two call sites).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/manager_loop.py` \u2014
  `hooks=`/`cancel_event=` wiring onto the child `PipelineEngine`; `cycle_index` on
  `_subgraph_runs` entries; `_branch_id` scoping (`cycle:{manager_node_id}:{cycle}`).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/pipeline.py` \u2014 `cycle_index` on
  the subgraph-completion record; `_branch_id` scoping (`subgraph:{node.id}`).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/parallel.py` \u2014
  `emit_node_events=False` on branch-engine `run_subgraph()` calls (avoids double-counting
  branch node events already emitted with `via_parallel=True`).
- `modules/loop-pipeline/amplifier_module_loop_pipeline/pipeline_events.py` \u2014
  `PIPELINE_STAGE_RETRYING` (pre-existing constant; new emission occasion only).
- Tests exercising this surface (added/extended in PR #120, unchanged by this entry):
  `modules/loop-pipeline/tests/test_retry.py`, `test_subgraph_runner.py`,
  `test_manager_loop.py`, `test_parallel_branch_observability.py`,
  `test_p8_continue_on_fail.py`.

### Dated compatibility disposition (2026-09-16, ratified completion-event identity)

This corrects the public meaning of `session_id` on the `pipeline:node_complete`
signal §30 added; it is consumer-breaking for readers that interpreted that event
field as a worker id. The exact C15.5 rule and ratification are preserved in
`contracts/engine-surface.v2-candidate.md` (SHA-256
`1d2d90ae022e285208dc109cce8a8faafe02d1bc76187447b890a0f48f219b19`) and
`contracts/engine-surface.ratification-20260916.md`.

**§30 compatibility disposition:** outer-engine completion emitters leave generic
`session_id` to normal HookRegistry defaults, where it identifies the emitting
coordinator/host. A supplied `Outcome.session_id` is emitted as
`worker_session_id`, never as a generic override. The change preserves attempt
counts, execution indexes, branch scope, event names, worker-result parsing,
checkpoint/fidelity/routing/retries, and pipeline behavior; it adds neither a new
event nor a synthetic identity.

Readers must never interpret `worker_session_id ?? session_id` as a worker
lookup: a corrected no-worker completion can contain only an emitter id. Classify
historical records only from positive producer version and commit provenance.
Unknown provenance and dangling worker references remain unclassified; captures
are never rewritten. `MIGRATION.md` carries the same release guidance. This branch
is unreleased: a published release must name its eventual first corrective version
and commit, which is the boundary rather than a new event schema/version field.

The candidate-bound acceptance test
`tests/test_pipeline_events.py::TestNodeCompleteIdentity::
test_ratified_c15_5_keeps_parent_hook_session_and_worker_reference` checks the
exact candidate bytes and receipt against a real HookRegistry run. Companion cases
cover worker success, failure on final retry attempt 2, empty/`None` references,
unknown references across independent same-node registries, and all nine completion
emitters; existing controls retain skip, timeout, child-resolution, subgraph
exception, fuse, and parallel behavior.

---

## 31. Ledger Entry for PR #134: Retry-Budget Validation (Conformance Restoration) and
Tool-Command/Handler-Mismatch Rejection (Stricter-Than-Spec Admission)

> **This entry is a ledger entry for already-merged work, not new work.** PR #134
> (commit `d792807`, "fix: validate DOT retry budgets", @robotdad) shipped two `validate()`-time
> structural checks without a corresponding entry in this file. Credit for the implementation
> belongs to the PR's author; this entry is written after the fact to close the ledger gap and
> to classify each half of the change honestly — they are not the same kind of change.
>
> **depends-on:** §2, §3 (this entry validates the exact attributes those extensions define:
> `default_max_retries`/`default_max_retry` and node-level `max_retries` inheritance)
>
> **upstream action:** not applicable to the retry-parsing half (conformance restoration, see
> below — canonical spec already requires this). Not applicable to the handler-mismatch half
> either: it is a strictly local admission-time narrowing that refuses a subset of graphs the
> spec would silently admit; it does not ask the spec to change, so there is nothing to propose
> upstream.

**What shipped:**

1. **`retry_budget_non_negative` — a conformance restoration.** The canonical spec declares
   both the graph-level default and the node-level override as typed `Integer` attributes:
   `default_max_retries` (`attractor-spec.md:139`, also `:1993`) and `max_retries`
   (`attractor-spec.md:152`, also `:2010`). Before this PR, the DOT parser silently coerced
   malformed values (`int(val)` truncated fractions like `1.5`→`1`, accepted `True` as `1` since
   Python's `int(True) == 1`, and raised an unhandled `ValueError`/`TypeError` on non-numeric
   strings instead of producing a diagnostic). `_parse_non_negative_retry_count()`
   (`retry.py`) and the new `_check_retry_budgets()` validation rule (`validation.py`) now reject
   negative values, booleans, fractions, and unparseable strings at `validate()` time with a
   named `ERROR` diagnostic, for both the node attribute and both graph-level aliases
   (`default_max_retry` / `default_max_retries`). **This is a restoration, not an extension:**
   the spec already declares these attributes as `Integer`; the implementation previously
   accepted values the spec's own type never permitted, and silently mis-executed rather than
   diagnosing them. No spec change is needed and no `upstream action` applies.

2. **`tool_command_requires_tool_handler` — a stricter-than-spec admission rule.** Canonical
   spec §4.5 (`CodergenHandler`, `attractor-spec.md:656-705`) never reads or references the
   `tool_command` attribute at all; the spec is silent on it for a codergen-resolved node, which
   means a spec-conformant `CodergenHandler` simply ignores a `tool_command` attribute sitting on
   a node it handles — the spec permits (by omission) a graph where `tool_command` is present but
   inert. This PR's `_check_tool_command_handler()` (`validation.py`) makes that shape a
   validation `ERROR`: a non-empty `tool_command` on a node whose *effective* handler resolves to
   a recognized non-tool built-in (codergen, conditional, start, exit, …) is now rejected outright,
   not silently ignored. **This is a real narrowing, plainly stated:** we now refuse to execute a
   graph the canonical spec would admit and run (just with the attribute quietly doing nothing).
   Unrecognized/custom `type=`/`node_type=` values are deliberately exempted (`_effective_handler_type()`
   returns `None` for any unknown explicit type), preserving the custom-handler extension point —
   the rule only fires when the *resolved* handler is a recognized non-tool built-in, never for an
   unregistered extension type the runtime hasn't seen yet.

**Why this framing matters:** conflating the two would either overstate the retry-parsing fix
as a behavior change requiring upstream sign-off (it doesn't — the spec's own `Integer` type
already prohibited the values now rejected) or understate the handler-mismatch rule as "just
tightening validation" without naming that it refuses spec-legal graphs. Recording both
correctly is the point of this entry.

**Compatibility:** The retry-parsing restoration is backward-compatible for every graph that
was already supplying spec-conformant integer retry values; only malformed values that were
previously mis-executed (truncated, coerced, or silently defaulted via an uncaught exception
path) now produce a clear diagnostic instead. The handler-mismatch rule is a **breaking**
narrowing for the specific, narrow case of a `tool_command` attribute present on a node
resolving to a recognized non-tool handler — such a graph now fails `validate()` where it
previously ran with the attribute silently inert.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/dot_parser.py: _set_graph_attr()` —
  preserves the raw parsed graph-level retry default instead of coercing it at parse time
- `modules/loop-pipeline/amplifier_module_loop_pipeline/retry.py: _parse_non_negative_retry_count()` —
  the shared non-negative-integer parser (used by both the runtime `RetryPolicy` and validation)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/validation.py: _check_retry_budgets()`,
  `_check_tool_command_handler()`, `_effective_handler_type()`
- `docs/DOT-AUTHORING-GUIDE.md` — documents both structural errors under "Static Lint Rules"
- Tests: `modules/loop-pipeline/tests/test_dot_parser.py`, `test_retry.py`, `test_validation.py`

---

## 32. Ledger Entry for PR #106: `attractor lint` as a Separate Entry Point (§7.4)

> **This entry is a ledger entry for already-merged work, not new work.** PR #106 ("attractor
> lint — five topological basin-lint rules + CLI") shipped claiming no `specs/EXTENSIONS.md`
> entry was needed. An independent post-merge audit judged that call "arguable, and I'd add
> one" — the discriminator for whether an entry is owed is the **entry point** a change lands
> on (advisory `lint()` vs. admission-gating `validate()`/`validate_or_raise()`), not the
> severity of the findings it produces, and a separate advisory entry point is itself a fact
> about the implementation worth recording even though it widens nothing. This entry pays that
> down. Credit for the implementation belongs to PR #106; this entry is written after the fact.
>
> **depends-on:** none
>
> **upstream action:** not applicable — canonical spec §7.4 explicitly permits custom/additional
> lint rules as an extension point (`extra_rules` parameter on `validate()`; see §7.3-7.4 of the
> canonical spec), and `lint()` composes exactly that permitted mechanism. `validate_or_raise()`
> (the admission-gating entry point) is untouched by this change. Nothing here diverges from or
> narrows the spec, so there is no upstream ask.

**What shipped:** A new `lint()` public entry point (`validation.py`) distinct from
`validate()`/`validate_or_raise()`, plus a CLI subcommand (`attractor lint <file.dot>`) that runs
it. `lint()` runs everything `validate()` runs (LINT-001–018, the structural rules, including the
two admission-gating rules from §31 above) **plus** five additional topological ("basin-lint")
rules that reason about cycle structure and handler semantics rather than per-attribute syntax:

- **TOPO-001** (`ERROR`) — dead conditional edge out of a `diamond` (`ConditionalHandler`) node:
  `outcome!=success` / `outcome=fail` conditions on an edge out of a diamond can never fire,
  because `ConditionalHandler` always returns `SUCCESS` unconditionally and `FAIL` is fail-fast
  (never reaches a diamond via a plain edge). This was the root cause of 8 shipped examples
  carrying dead corrective edges for months before this rule existed.
- **TOPO-002** (`WARNING`) — ambiguous multi-match on a tool node (stale `tool.last_line` +
  `outcome=fail` both matching on a retry visit).
- **TOPO-003** (`WARNING`) — acyclic graph (no corrective cycle at all); flags a candidate for
  "this should have been a recipe, not an attractor," while explicitly allowing deliberate
  one-pass pipelines.
- **TOPO-004** (`WARNING`) — a cycle (SCC) with no explicitly-gated exit edge.
- **TOPO-005** (`WARNING`) — a cycle whose continuation/exit rests solely on LLM say-so, with no
  deterministic (tool or human-gate) evidence gate on the cycle.

*Addendum (2026-08-15): the family has since grown on the same advisory entry point —
**TOPO-006** (`WARNING`, issue #173: failure outcome routed into the terminal success node),
**TOPO-007** (`WARNING`, issue #253: goal-gate retry budget structurally dead when every
success-path walk from the gate's retry target back to the exit crosses a `loop_restart` edge,
whose traversal resets the budget — the ATX-12 fresh-attempt semantics — leaving the loop bounded
only by the step cap), and **TOPO-008** (`WARNING`, issue #254: inert evidence gate — a tool node
that runs a real check and routes on it, but sends two or more distinct `context.tool.last_line`
answers into the terminal success node, so the run ends green whichever answer it got; the
`attractor lint` sibling of the authoring checker's A10, issue #245), and **TOPO-009**
(`WARNING`, issue #226: an `outcome=<status word>` edge condition on a node that also steers
itself by an unconditional status-word `label=` — `outcome` resolves `preferred_label` before
`status` here, the §22 divergence above, so the label silently decides a route the author read
as a status). Listed here so this entry
stays the complete catalog of the `lint()`-only rule family; per this entry's own discriminator
(the **entry point**, not the rule count), none of them owed a new ledger entry. All four are
documented in `docs/DOT-AUTHORING-GUIDE.md` with fix examples.

*Addendum (2026-08-18, issue #200): **TOPO-010** (`WARNING`) joins the same advisory entry point
— a `shape=folder` node whose **static relative** `dot_file=` target is absent at lint time. It is
the author-time sibling of §10's node-entry `ChildDotResolutionError`: the same information, one
step earlier, for the author who simply typo'd a path. It is deliberately advisory and can never be
an ERROR, because the linter cannot distinguish a typo from a child graph an upstream node writes
mid-run — write-then-run composition is a supported shape (§10), and an ERROR would block every
composition graph including `examples/objective/objective-runner.dot`. It skips absolute targets
(a lint-time absolute path says nothing about the run-time machine), any target containing `$`
(resolved from run-time context per §21 — and the exact shape a composition graph uses), and any
graph with an empty `source_dir` (an inline DOT source has no backing file, so there is no honest
base directory to resolve against; the `lint()` library entry point and
`test_examples_lint_clean.py`'s sweep are therefore untouched). `attractor lint` seeds
`graph.source_dir` from the `.dot` file's own directory for this rule, the same way `attractor run`
already does. Measured over this repository's shipped corpus: **zero** of the 33 `examples/**/*.dot`
graphs fire it. Pinned by `test_topological_lint.py::TestFolderDotFileAbsent` and
`modules/pipeline-runner/tests/test_lint_folder_dot_file.py` (the rc=0 contract).*

TOPO-009 is the first rule in the family whose whole subject is a ledgered divergence rather than
a topology defect: §22 / ATX-5 is deliberate and load-bearing, and the rule does not argue with
it — it makes the choice visible to an author who never read the ledger. Its scope was set by
measurement, not by taste: the shape issue #226 first proposed fires on 23 of this repository's
63 shipped `.dot` graphs and the issue's own suggested conservative form on 6, while the shipped
form (the collision scoped to one node's out-edges, and to the unconditional labelled edges spec
§3.3 Step 2 can actually select) fires on zero. That zero is pinned by
`test_topological_lint.py::TestOutcomeLabelShadowingCalibration`.*

*Addendum (2026-08-18, issue #261): **VOCAB-001** (`WARNING`) joins the same advisory entry point,
and opens a second family on it — an *inert-vocabulary* rule, about attribute spelling rather than
topology or command content. It fires on a codergen node that carries **no `prompt=` at all** but
does carry a spelling from `context/dot-reference.md`'s invented-attribute table (`instruction=`,
a node-level `goal=`, `attractor_goal=`, `agent=`, `handler=`, `attractor_handler=`). `dot_parser`'s
`_NODE_FIELD_MAP` promotes exactly `{label, shape, type, prompt}`; everything else survives as an
inert `node.attrs` entry no handler reads — so such a graph parses, validates, and runs its LLM
nodes with no prompt, with no error and no visible difference from a configured one. Measured
(issue #261): two graded sessions authored twelve-node pipelines with `instruction=` on all twelve
nodes and `prompt=` on none; one of them linted **rc=0** with a single unrelated warning. The
near-miss sibling `prompt_on_llm_nodes` (in `validate()`) could not see them: it requires no prompt
**and** no explicit label, and every evidence node was labelled. VOCAB-001 is deliberately advisory
and can never be an ERROR — it infers *intent* from an attribute the engine is entitled to ignore,
and a graph may legitimately carry passthrough attributes the rule does not know about. It skips a
node that has a real `prompt=` (carrying an extra attribute alongside a real prompt is not a
defect), every non-codergen handler (a tool/human-gate/conditional/fan-in/sub-pipeline node never
takes a prompt), start and exit nodes, and — unlike `prompt_on_llm_nodes`'s
`SHAPE_TO_HANDLER.get(shape, "codergen")` — any node whose shape is *unrecognized*, because §38
above makes that a dispatch refusal and `shape_resolvable` already ERRORs on it; treating it as an
LLM node would double-diagnose. Measured over this repository's shipped corpus: **zero** of the 33
`examples/**/*.dot` graphs fire it. Pinned by
`test_inert_vocabulary_lint.py` (including
`test_vocab_001_fires_on_zero_shipped_examples`, the calibration pin, and the false-positive class
in `TestVocab001FalsePositives`). The invalid-`fidelity=` half of issue #261 needed no new rule:
`fidelity_valid` (WARNING, in `validate()`) already reports it, and
`TestFidelityValidCoversIssue261` pins that so it cannot silently regress.*

**Why a separate entry point, not folded into `validate()`:** the five TOPO rules are
judgment calls about pipeline *design quality* (is this graph shaped like a converging
attractor?), not about whether the graph is *executable*. `validate_or_raise()` — the
admission-gating entry point that decides whether a pipeline runs at all — is untouched;
every one of the five rules is reachable only through `lint()`, and only TOPO-001 defaults to
`ERROR` severity within `lint()`'s own exit-code contract (errors → exit 1, warnings → exit 0
unless `--strict`). This is exactly the kind of extension canonical §7.4 anticipates: additional
rules layered on top of, not instead of, the spec's own validation surface.

**Compatibility:** Fully additive. No existing `validate()` or `validate_or_raise()` caller is
affected; `lint()` is a new, separately-invoked surface. A pipeline that was runnable before
this PR remains equally runnable after it — `attractor lint` is an author-time advisory tool,
never consulted by the engine at run time.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/validation.py` — `lint()` entry point;
  `_check_dead_conditional_edge()` (TOPO-001) and the four sibling TOPO-002–005 checks;
  `_check_inert_prompt_vocabulary()` (VOCAB-001)
- `modules/pipeline-runner/amplifier_module_pipeline_runner/cli.py` — `attractor lint` subcommand
- `docs/DOT-AUTHORING-GUIDE.md` — "Static Lint Rules (`attractor lint`)" section documents all
  five rules with fix examples
- Tests: `modules/loop-pipeline/tests/test_topological_lint.py`,
  `modules/loop-pipeline/tests/test_examples_lint_clean.py`,
  `modules/loop-pipeline/tests/test_inert_vocabulary_lint.py`

---

## 33. Main-Loop No-Matching-Edge Hard-Fail

> **This extension DIVERGES from canonical spec §3.2.** Canonical spec §3.2 step 6
> (`attractor-spec.md:388-393`) specifies: when no next edge is selected, return the last
> outcome unchanged if it is `FAIL`; otherwise return `Outcome(status=SUCCESS, notes="Pipeline
> completed")` — a dead end is treated as a normal, successful pipeline completion regardless of
> whether the graph's author intended that node to be a true exit. Our engine instead hard-fails
> in every case: a dead end always terminates the pipeline with `status=FAIL` and a
> `PIPELINE_ERROR` event carrying `error_type=no_matching_edge`, whether or not the last outcome
> was `FAIL`. See `SPEC_CONFORMANCE.md` ATX-11 for the ledger entry and `PRINCIPLES.md` for the
> walk-upstream note.
>
> **depends-on:** none
>
> **upstream action:** declining, reason: `strongdm/attractor` has had no commits since
> 2026-03-17, has issues disabled, and its own open community spec-correction PRs (#9, #10)
> have sat unmerged for 4+ months — filing there would not land. The divergence is tracked
> here instead.

### The decision

This was an unledgered divergence: the engine has hard-failed on no-matching-edge since its
initial commit (verified against `git log` — the behavior predates and is unrelated to PR #66,
which only removed a duplicate resume-path check). A session audit found the gap and initially
recorded it with a pending `DECIDE` disposition (ALIGN vs. DIVERGE); that disposition was never
committed to `SPEC_CONFORMANCE.md`, so the decision has been open, undocumented, and — because
`examples/pipelines/practical/bug-fix.dot`'s `escalated` node relies on exactly this hard-fail
behavior to report failure after writing its handoff artifacts (§8 backward-compat note in the
T0-4 restoration above notwithstanding) — **load-bearing** for a shipped exemplar.

**The decision: keep the hard-fail. Never a silent fallback; always a traceable failure
reason.** Rationale: a silent `SUCCESS` on an unrouted, dead-ended graph is the exact incident
class this engine exists to prevent. A real 2.4-hour pipeline run once exited `status=success`
with zero work product because a downstream signal was silently treated as acceptable
completion (see §25's incident motivation for the sibling case at the goal-gate layer). Applying
the spec's dead-end→SUCCESS rule at the main-loop level would reintroduce that same failure
mode one layer up: any graph with a genuinely unreachable or missing edge — an authoring
mistake, not a designed exit — would silently report success instead of surfacing the gap. A
loud, traceable failure (`PIPELINE_ERROR error_type=no_matching_edge`, plus
`terminate_pipeline()`'s `failure_reason`) costs an author a debugging session; a silent false
success costs an operator hours before anyone notices nothing happened.

**No behavior change in this entry.** The engine already behaves this way and has since its
first commit; this entry and the corresponding `SPEC_CONFORMANCE.md` update record the decision
that was made, not a code change.

**Compatibility note — `run_subgraph` behavior updated by issue-172 (separate decision).**
This §33 entry originally reserved any change to `run_subgraph`'s dead-end behavior as a
separate decision. That decision has now been made (issue-172):

- **Conditional-mismatch dead end** (outgoing edges exist but none matched): `run_subgraph()`
  now returns `Outcome(status=FAIL, is_explicit=False)` with a non-empty `failure_reason`
  naming the node and the unmatched outcome. This is consistent with the main loop's
  hard-fail posture above. A dead-ended parallel branch surfaces this failure in
  `parallel.results` (the entry carries `status=fail` and a non-empty `failure_reason`),
  where join policies and the fan-in can aggregate it.
- **No outgoing edges at all** (designed terminus): `run_subgraph()` still returns the last
  outcome unchanged — graceful subgraph completion. The distinction between the two cases
  is: `self.graph.outgoing_edges(current_node.id)` is non-empty (conditional mismatch) vs.
  empty (designed terminus).

The `folder`/`dot_file=` composition path is unaffected — it runs the child via a full child-engine
`run()` call, which already hard-failed on dead ends under this §33 entry.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/engine.py` — main loop's no-matching-edge
  hard-fail (`terminate_pipeline()` call + `PIPELINE_ERROR` emission with
  `error_type=no_matching_edge`, around the retry-target fallback check)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/engine.py: run_subgraph()` — the
  conditional-mismatch dead-end detection (`outgoing_edges` check after `select_edge` returns
  `None`); returns `Outcome(FAIL, failure_reason=...)` for mismatch, last outcome for terminus
- `modules/loop-pipeline/amplifier_module_loop_pipeline/engine.py: terminate_pipeline()` — the
  sole construction path for a routing-termination outcome in the main loop (see `AGENTS.md`
  common-pitfalls: never construct a fresh `Outcome(FAIL, ...)` inline at this boundary —
  it drops `failure_reason`). Note: `run_subgraph`'s dead-end path constructs its own
  `Outcome(FAIL, ...)` directly, which is correct here because it is not a routing-termination
  in the main-loop sense — it is a subgraph-level routing failure with its own traceable reason.
- `context/engine-semantics.md` §3 — documents both halves (main-loop hard-fail vs.
  `run_subgraph`'s two-case dead-end behavior) and is guarded against drift by
  `modules/loop-pipeline/tests/test_engine_semantics_doc_guard.py` (D-200a/b/c)
- `examples/pipelines/practical/bug-fix.dot` (`escalated` node) — the shipped exemplar that
  depends on this hard-fail to report failure after writing handoff artifacts

---
## 34. `suggested_next_ids` Type Coercion at Edge Selection (Bug Fix)

> **This is a bug fix restoring intended behavior, not a new extension.** The spec (§3.3 Step 3)
> and this codebase's own `Node.id: str` / `Edge.to_node: str` contract (`graph.py`) have always
> treated node IDs as strings; nothing here changes that contract or adds a new capability.
>
> **depends-on:** none (this closes a gap between the canonical string-ID contract and the code
> that was supposed to enforce it; it does not build on or narrow any other ledger entry)
>
> **upstream action:** not applicable — no spec change is needed and no compatibility-banner
> impact applies. This restores behavior the canonical spec's own string node-ID contract
> already required; the implementation previously accepted a type the contract never permitted
> and silently mis-routed or hard-failed instead of matching correctly.

**Found by:** a 6-lens council review convened while reviewing PR #133 ("preserve spawned agent
outcomes"). The bug is pre-existing and independent of #133 — present on `main` before and
after that PR — but #133's whole premise (making an explicit child `report_outcome` verdict
survive the `session.spawn` boundary reliably) increases how much pipelines lean on
`suggested_next_ids` surviving that boundary correctly, so the same latent bug becomes more
consequential once spawn-path explicit routing is the norm rather than the exception. PR #133
should merge after this lands; nothing in #133 introduces or worsens the bug below.

**What was broken:** `edge_selection.select_edge()` Step 3 compared
`e.to_node == suggested_id` with no type coercion. `Outcome.suggested_next_ids` travels through
several JSON-parsing paths (`backend.py`: `_find_report_outcome_call`, `_outcome_from_structured_output`,
`_outcome_from_spawn_result`, `_parse_outcome`'s pure-JSON and embedded-verdict-recovery
branches) with no per-element type validation before construction. A spawned child (or any
`report_outcome` caller) that emits a bare-number ID in JSON — `{"suggested_next_ids": [3]}`
instead of `{"suggested_next_ids": ["3"]}`, an easy LLM slip — produced a Python `int`, and
`"3" == 3` is always `False`. Depending on graph shape this manifested two ways:

- **With a competing unconditional edge present:** Step 3 silently failed to match, routing
  fell through to Step 4's weight/lexical tiebreak, and the pipeline silently ran the WRONG
  node. No error, no trace.
- **Without one:** Step 4 also found nothing (fail-fast / no eligible unconditional edge), and
  the engine hard-failed with the generic `"No matching edge from node 'X'"` message, which
  named neither the rejected suggestion nor the edges that existed — untraceable.

**The fix:**

- `edge_selection._coerce_suggested_id()` — normalizes one `suggested_next_ids` entry to its
  canonical node-ID string before comparison. Policy: `str` passes through unchanged; `int`
  (excluding `bool`, a `int` subclass but never a sane ID) is coerced via `str(value)` (`3 ->
  "3"`); anything else (`bool`, `float`, `dict`, `list`, `None`, ...) is a genuinely malformed
  shape, not a type slip, and is rejected — logged as a warning naming the value and its type,
  and skipped so one bad entry doesn't prevent the rest of the list from being tried. Floats are
  deliberately NOT coerced: `3.0` is ambiguous against node `"3"` vs a literal node `"3.0"`, and
  silently picking one would be exactly the "coerce into something plausible" failure mode this
  fix is designed to avoid for compound/ambiguous shapes.
- `engine.PipelineEngine._no_matching_edge_reason()` — the `no_matching_edge` failure message
  (still prefixed `"No matching edge from node 'X'"` for backward compatibility with existing
  substring checks) now appends, when the outcome carried `suggested_next_ids`, the suggested
  IDs and the outgoing edge targets that actually existed, so a genuinely unresolvable
  suggestion (wrong ID, or a shape `_coerce_suggested_id` correctly rejected) produces a
  traceable diagnostic instead of a dead end.
- The goal-gate-retry lookup at `engine.py` (`gate_result.suggested_next_ids[0]` ->
  `self.graph.nodes[retry_node_id]`) applied the same unguarded-comparison *class* of risk (an
  uncaught `KeyError` on a type-mismatched or unresolvable ID) even though it is currently
  protected by `_check_goal_gates()`'s own membership check on the sole path that constructs
  such an outcome today. Hardened to use the same `_coerce_suggested_id` + membership check
  rather than a second, divergent rule for the same "suggested next ID" concept, degrading to a
  diagnosed failure instead of a crash if a future producer ever violates that invariant.

**Grep audit (repo-wide):** every other `self.graph.nodes[...]` dict index in `engine.py`
(`edge.to_node`, `fan_in_node_id`, `start_node_id`, `gate_node_id`) is keyed by an ID the engine
itself derived from the graph's own structure, or already validated via an `in` check
(`_resolve_failure_retry_target`) — none of them consume raw LLM/tool-reported IDs directly. No
other instance of the string/int boundary risk was found in the module.

**What is unchanged:** the JSON-parsing call sites in `backend.py` are untouched — the fix is
applied once, at the actual point of comparison, so it covers every current and future producer
of `Outcome.suggested_next_ids` uniformly rather than duplicating validation at each parse site.

**Tests:** `modules/loop-pipeline/tests/test_spawn_suggested_next_ids_coercion.py` — end-to-end,
through the real `session.spawn` path (`AmplifierBackend._run_via_spawn` -> `_parse_outcome`)
and the real `PipelineEngine`, not synthetic `Outcome` objects. Covers both graph shapes (with
and without a competing fallback edge) with an adversarial, JSON-round-tripped int payload.

---

## Conformance Restoration Note (T0-4)

**What was retired:** An unledgered dialect where non-`shape=parallel`, non-component nodes
with two or more simultaneously-matching conditional outgoing edges fanned out to ALL matching
targets in parallel (via `select_all_matching_edges` → `_execute_parallel_fan_out`), then
required a fan-in node.  This behavior was never documented in this ledger.

**What was restored:** §3.3 single-edge selection — `best_by_weight_then_lexical(condition_matched)` —
is now the sole edge-selection path for non-`shape=parallel`, non-component nodes.  When
multiple conditional edges simultaneously match, the engine deterministically picks exactly one:
the highest-weight match, with lexical target-id tiebreak.

**What is unchanged:** `shape=parallel` fan-out (extension #18) and component-node parallelism
(ParallelHandler) are untouched.  These are spec-sanctioned explicit parallelism constructs.

**Walk-upstream note (PRINCIPLES.md):** This is a conformance restoration, not a new extension.
No spec change is needed.  The canonical spec at §3.3 already prescribes single-edge selection;
this implementation now fulfills it.  See `SPEC_CONFORMANCE.md` ATX-10 for the ledger entry.

**Compatibility-banner note:** The banner at the top of this ledger promises that community
`.dot` files written against the canonical spec continue to work without modification.  While
the multi-match dialect was live, that promise was compromised for any spec-conformant graph
in which two conditional edges could simultaneously match (the spec prescribes one deterministic
successor; the engine ran both).  With this restoration the engine's edge selection matches the
spec letter, and the banner is true again for edge selection.  Graphs that deliberately relied
on the retired dialect must express parallelism explicitly (`shape=component` or `shape=parallel`,
extension #18).

---

## 35. Spawned-Agent Outcome Transport and `report_outcome` Ordering Barrier

> **depends-on:** §25
>
> **upstream action:** not applicable — spawned-agent outcome transport is implementor-level semantics inside the canonical backend contract, not a divergence from it. Canonical §4.5 fixes the boundary as `run(node, prompt, context) -> String | Outcome` plus the `status.json` audit trail, and says so in as many words: "How you implement this interface is up to you. The pipeline engine only cares that it gets a String or Outcome back" (`specs/canonical/attractor-spec-canonical.md:715`, `:718`, `:709`). Canonical §1.4 delegates the same way one level up: "What that backend does internally is entirely up to the implementor" (`:58`). A tool-based verdict channel between a child session and its parent lives entirely inside that delegated space — the return contract and the status-file contract are unchanged — so there is nothing here to propose upstream.

**What:** The `loop-agent` orchestrator transports a spawned child's semantic
`report_outcome` verdict through the canonical `orchestrator:complete` event without changing the
orchestrator's `execute(...) -> str` return contract. The mechanism is one chain: the child calls
the `report_outcome` tool; `loop-agent` publishes that verdict as structured metadata on the
completion envelope; foundation's `PreparedBundle.spawn` capture hook copies the metadata verbatim
into the spawn result; and `loop-pipeline`'s backend prefers the explicit verdict over anything it
could infer from the child's prose. `metadata.report_outcome` is the only channel by which a
spawn-path `Outcome` carries `is_explicit=True`.

### Completion envelope

Every `AgentOrchestrator.execute()` invocation emits exactly one `orchestrator:complete` event,
including initialization failures and raised exceptions. Its payload has two deliberately
separate layers:

```json
{
  "orchestrator": "loop-agent",
  "status": "success | incomplete | cancelled",
  "turn_count": 2,
  "metadata": {
    "report_outcome": {
      "status": "success | partial_success | retry | fail",
      "preferred_label": "optional",
      "suggested_next_ids": ["optional"],
      "context_updates": {"optional": "value"},
      "notes": "optional",
      "failure_reason": "optional"
    }
  }
}
```

Top-level `status` is **only lifecycle state**:

- `success` — natural completion
- `incomplete` — max-turn, tool-round, context, or awaiting-input limit; initialization/provider/
  tool-loop exception (event is emitted before the original exception is re-raised)
- `cancelled` — cooperative or task cancellation

The semantic node verdict lives only in `metadata.report_outcome`; it does not redefine lifecycle
status. `metadata` is `{}` when no successful report belongs to that invocation, and interrupted
invocations do not promote a partial report. The mounted report tool's `last_outcome` is reset
before each invocation so state cannot leak between calls. `turn_count` is the per-invocation
number of attempted provider calls, computed from the cumulative provider-call counter.

Because the envelope carries a real lifecycle status, an interrupted child does not reach its
parent disguised as a clean one. Foundation's spawn-result assembly defaults `status` to
`"success"` when no completion event arrives (`_prepared.py`), so the emission is what makes the
difference observable: a child that burned its `max_turns` reports `status="incomplete"`, which is
not in the backend's `_SPAWN_SUCCESS_STATUSES`, so an empty-output limit-terminated child is
recorded FAIL (`"No output from child session"`) rather than a silent success. This is fail-loud
by intent and consistent with §25's fail-closed direction; it is called out here because it
determines an outcome, not merely an observability field. Children that produce output are
unaffected — that path consults the lifecycle status only when no explicit verdict is present.

### Ordering barrier

Ordinary assistant tool-call batches retain configured parallel execution. A batch containing
**at least one** `report_outcome` call is the exception: every call in that batch executes
sequentially in the provider-declared order. This barrier is required because `last_outcome` is a
single semantic completion register. For multiple valid reports, the last successful declared
report wins. A later report that fails argument validation or execution does not erase the prior
valid report. After the complete declared batch finishes, any successful `report_outcome` call
terminates the current outer `execute()` invocation without another provider call or automatic
follow-up processing. Already-queued follow-ups remain queued; they are not cleared or consumed by
the terminal report path and may be processed by a later explicit `execute()` invocation.

### Precedence Policy

A child process may emit both an explicit structured verdict (via `report_outcome`) and trailing
prose in its response. **The precedence rule is explicit: structured `report_outcome` status
supersedes contradicting trailing prose.** A spawned agent that returns `status: fail` in its
report-outcome metadata but then writes "all done, mission accomplished" as closing text is
recorded as FAIL; the documented verdict takes precedence over cheerful prose. The parent
consults `metadata.report_outcome` BEFORE inspecting the prose output, whether that output is
empty or not; only when no explicit verdict is present does the output content determine the
outcome via the §25 verdict-recovery ladder. The spawn path and the direct tool-loop path sit on
the same footing: in both, a tool-declared `report_outcome` is the canonical judgment.

### Compatibility

This is additive at the spawn boundary:

- `execute()` returns the loop's final string unchanged.
- Consumers that ignore `orchestrator:complete.metadata` see the documented lifecycle envelope.
- Spawn consumers opt into explicit verdict transport through `metadata.report_outcome`;
  status-only spawn results are non-explicit.
- Parallel execution is unchanged for batches without `report_outcome`.

### Implementation locations

- `modules/loop-agent/amplifier_module_loop_agent/__init__.py` —
  per-invocation reset, exactly-one completion emission, lifecycle classification, provider-call
  `turn_count`, and `metadata.report_outcome` transport
- `modules/loop-agent/amplifier_module_loop_agent/agent_session.py` —
  provider-call counting, invocation termination reason, the `report_outcome` batch ordering
  barrier, and the terminal report path
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` —
  spawn-result precedence, semantic `Outcome` reconstruction, response/session preservation, and
  full-fidelity transcript continuity
- `modules/loop-agent/tests/test_orchestrator_completion.py`,
  `modules/loop-agent/tests/test_parallel_gating.py`, and
  `modules/loop-pipeline/tests/test_backend_fidelity.py` — contract tests
- `modules/pipeline-runner/tests/test_spawn_report_outcome_transport.py` — the CROSS-BOUNDARY
  regression. The contract tests above each cover one side of the seam; this one runs the real
  producer (`loop-agent`), the real verdict tool (`tool-report-outcome`) and the real consumer
  (`loop-pipeline`) in a single test, so it proves the envelope TRAVELLED rather than that each
  side would have honored one. It is the test that goes red if the transport is removed.

---
### RETCON (2026-08-29, maintainer ruling, WAVE 4) -- superseded by the spec-native `status.json` channel

**Ruling:** the spec's own channels -- the returned `Outcome`/`str`, the `status.json` audit-trail
file (Sec 4.5 / Appendix C, Sec 41 below), process exit codes, and plain files -- are RETCONNED as
THE taught and implemented way for a worker (including a SPAWNED child) to deliver an explicit
outcome. `report_outcome` (this section) is not deleted, but it is no longer the primary, taught
mechanism; it is a compatibility channel functional through a deprecation window.

**What changed (WAVE 4, `feat/status-json-worker-transport`):**

- `amplifier_module_loop_pipeline.status_contract` (new) injects the ABSOLUTE path to a node's
  stage-directory `status.json` -- plus the Appendix C envelope -- directly into the instruction
  handed to every SPAWN-capable worker (`backend.py::_run_with_spawn`), via a `ContextVar` mirroring
  `worker_observability.py`'s existing seam so the `CodergenBackend` protocol itself is untouched.
  This is the missing piece that makes Sec 41's status-file contract reachable by a spawned child in
  the first place: a spawned process has no way to discover the path unless told.
- `modules/loop-amplifier-agent` (ruling 5): its `ReportOutcomeTool` `coordinator.mount("tools", ...)`
  reach-in onto the HOSTED amplifier-agent's per-turn coordinator is DELETED, along with the
  `report_outcome`-nudge appended to every prompt. Reaching into a different agent runtime's
  internals to mount a tool it never declared is exactly the internals-reach-in ruling 5 forbids --
  even though the mechanism worked. The hosted amplifier-agent now writes `status.json` with its OWN
  file-editing tools, per the injected instruction; this adapter's own seam shrinks to spawning,
  handing over the (contract-carrying) prompt, and returning the reply -- files and `status.json` are
  the channel, not a tool call this module polices. `metadata.report_outcome` from this adapter is now
  always empty (never fabricated) -- see `tests/test_orchestrator.py::
  test_envelope_shape_never_fabricates_report_outcome`.
- `loop-agent`'s OWN `report_outcome` mechanism (this section, above) is UNCHANGED and keeps working
  -- it is the real, bundled `tool-report-outcome` tool, not a reach-in, and this ruling does not
  retire it during the deprecation window. Its taught system prompts
  (`modules/loop-agent/amplifier_module_loop_agent/prompts/system-{anthropic,gemini,openai}.md`) now
  lead with the status-file contract; `report_outcome` is documented immediately after as
  "legacy, still honored."
- The `direct` worker (in-process tool loop) already satisfied the spec's FIRST channel before WAVE 4
  (it returns an `Outcome` in-process); it is functionally unchanged here. Its own bridged
  `tool-report-outcome` mount is left in place mechanically (nothing else in this change depends on
  removing it) -- ledgered for a follow-up, not touched now.

**Precedence, restated for the spawn path specifically (Sec 41 already governs this generically, now
pinned for spawn too):** `status.json` (filesystem, spec-native, outermost, last-mile) wins over a
`metadata.report_outcome` verdict folded in earlier, in the same turn -- see
`modules/loop-pipeline/tests/test_status_file_contract.py::test_sf011_spawn_both_channels_present_status_json_wins`.
A spawned child using ONLY the old `metadata.report_outcome` channel (no `status.json` at all) is
still honored unchanged -- see
`test_sf010_spawn_metadata_report_outcome_alone_still_works` in the same file.

**Removal:** tracked as a follow-up, not done here. `modules/tool-report-outcome` and `loop-agent`'s
own mounting of it are NOT deleted by this RETCON -- only `loop-amplifier-agent`'s reach-in copy is.

---
### status: REMOVED (2026-08-30, maintainer ruling, WAVE 5 -- `feat/spec-repair`)

**Ruling:** "we allowed drift from the spec to creep in; this release is a repair of that misstep."
`report_outcome` is REMOVED, full stop -- no compat window, no deprecation period. The WAVE 4 RETCON
above (dated 2026-08-29) said removal was "tracked as a follow-up, not done here"; this note is that
follow-up, landing one day later in the same repair effort. This entry's BODY (the completion-envelope
shape, the ordering barrier, the precedence policy) stays put -- the ledger is append-only and describes
what shipped historically -- but none of it is live code any more as of this note.

**What actually changed:**

- `modules/tool-report-outcome/` (the `ReportOutcomeTool` module, its `mount()`, its tests) is DELETED
  in full -- not deprecated, not left importable behind a flag.
- `loop-pipeline`'s `backend.py` no longer reads `metadata.report_outcome` anywhere: the former
  hoisted precedence check in `AmplifierBackend._run_with_spawn` is gone, `_outcome_from_spawn_result`
  only recovers the orchestrator's own lifecycle `status` (never an explicit verdict), and
  `_find_report_outcome_call` is deleted outright (it was the shared helper both the spawn path and
  `_outcome_from_structured_output` called). The direct-worker tool loop
  (`workers/direct_worker.py::_tool_loop_result`) no longer checks for a `report_outcome` tool call
  either. **What is NOT orphaned:** §25's fail-closed explicit-verdict ladder (`_parse_outcome`
  against `result.text` / spawn `output`, with the empty-text goal-gate-fails-closed rule) is
  unconditionally reachable now -- it was already the SECOND rung of the old priority order, so
  deleting the report_outcome-checked-first rung above it left the remaining ladder intact and,
  for the direct path, simplifies to exactly §25's ladder with nothing preceding it. §41's
  `status.json` read-side (`status_file.py::read_status_override`) is wired at the handler layer,
  entirely outside `backend.py`'s spawn/tool-loop methods, so it is untouched by any of this.
- `loop-agent` no longer mounts, resets, or reads a `report_outcome` tool: the per-invocation
  `last_outcome` reset, the `_report_outcome_tool` lookup, and the `metadata.report_outcome`
  population in `_emit_completion` are all deleted. `orchestrator:complete`'s `metadata` is now always
  `{}` -- `loop-agent`'s own "OWNED, not a reach-in" mechanism the WAVE 4 note preserved is exactly
  what this note retires. Its provider-default system prompts
  (`prompts/system-{anthropic,gemini,openai}.md`) drop the "report_outcome (legacy, still honored)"
  section entirely; the status-file contract is the only taught verdict channel now.
  `loop-amplifier-agent` already emitted an empty `metadata.report_outcome` since WAVE 4 (ruling 5)
  and required no further change to that specific behavior.
- `worker-parity-kit`'s fixtures (`broken_worker.py`) and consumer suite (`suite.py`) are re-anchored:
  the deliberately-broken fixtures fabricate a bare `"status": "success"` / `"partial_success"`
  lifecycle envelope with **empty** `metadata` (no verdict mechanism of any kind) instead of a fake
  `metadata.report_outcome` -- proving M3 ("never fabricate a verdict") against the SAME real reader
  (`backend._outcome_from_spawn_result`) the suite always used, now exercising the returned-Outcome /
  `status.json` reality rather than a channel that no longer exists.
- Tests that PINNED the removed precedence are deleted with the behavior, not weakened:
  `test_direct_worker_section35_precedence_regression.py`,
  `test_report_outcome_multiturn_convergence.py`, `pipeline-runner/tests/
  test_spawn_report_outcome_transport.py`, and the `test_sf010_*`/`test_sf011_*` pair in
  `test_status_file_contract.py` (SF-009 stays -- it does not depend on report_outcome). Six
  `report_outcome`-named tests in `loop-pipeline/tests/test_backend.py` and two in
  `test_unified_llm_wiring.py` are likewise deleted. `test_fail_closed_outcomes.py`'s FC-008 keeps
  its still-true `is_explicit=False` status-only half and drops the now-false "with report_outcome"
  half. `loop-pipeline/tests/test_worker_parity.py`'s `DirectWorkerHarness` no longer synthesizes a
  `metadata.report_outcome` envelope -- it never had a real mechanism producing one.
- `bundle.md` and `behaviors/dot-runner.yaml` (the partial that mounted `tool-report-outcome`) are
  updated/deleted accordingly; `pyproject.toml` dependency edges onto `amplifier-module-tool-report-
  outcome` are removed from `pipeline-runner`, `worker-parity-kit`'s comments, and
  `loop-amplifier-agent`.

**Precedence, restated one more time:** the spec's own channels -- the returned `Outcome`/`str`, the
`status.json` audit-trail file (§4.5 / Appendix C / §41), and process exit codes -- are the WHOLE of
the explicit-verdict story now. There is no third, tool-call-shaped channel layered on top.

**Conformance matrix:** rows pinning `report_outcome` behavior are flipped/removed alongside this note
(`specs/conformance/attractor-matrix.yaml`); see that file's own comments for the specific rows.

---
### addendum: the ordering barrier was RESIDUE (2026-09-06, owner ruling)

**Append-only.** Nothing above this line is edited; the WAVE 4 RETCON and the WAVE 5 `status:
REMOVED` note stand exactly as written. This addendum records what the owner ruled today and
what landed as a result.

**The question.** WAVE 5 removed the tool module and the `metadata.report_outcome` transport,
but its deletion list did not name three things, and they survived: `loop-agent`'s
`agent_session.py` still gated batch execution on a tool *named* `report_outcome`, this entry's
BODY still asserts that barrier as behavior, and two orphan artifacts survived. That left the
barrier ambiguous — live behavior, or unreachable residue?
`contracts/engine-surface.v1.md` therefore stated **no clause** about it and reserved the name;
`contracts/FREEZE-PACKET-engine-surface.v1.md` item 7 recorded it as the one open question, and
its Recommendation step 4 put the call to the owner.

**The ruling.** **Residue, not live behavior. Delete it. No new clause.** WAVE 5 removed the
tool repo-wide, so nothing could call it and nothing could satisfy either check: both code
paths were dead by construction, not merely unused. The BODY above is unchanged (the ledger is
append-only and describes what shipped historically); it is simply not a description of any
live code, and has not been since 2026-08-30.

**The three leftovers, deleted:**

1. **The post-batch gate** (`agent_session.py`, formerly ~:585-603). A successful tool call
   named `report_outcome` terminated the `execute()` invocation — no further provider call, no
   follow-up drain. Deleted; the tool loop now continues to the next provider call exactly as
   it does for any other batch.
2. **The sequential-batch ordering barrier** (`agent_session.py`, formerly ~:885-905). A batch
   containing at least one `report_outcome` call ran sequentially rather than under
   `asyncio.gather()`, so "the last declared report wins" would be deterministic. Deleted;
   batch semantics are uniformly the ordinary canonical §3.2 ones for every tool.
3. **The orphan artifacts.** `modules/loop-pipeline/tests/fixtures/report_outcome_convergence.dot`
   (referenced by nothing) is deleted.
   `modules/loop-amplifier-agent/tests/test_spawn_report_outcome_transport.py` is **renamed** to
   `test_spawn_status_file_transport.py`, not deleted: WAVE 4 already re-anchored its content to
   the status-file contract, so it proves a LIVE channel and only its name was residue.

Note that `modules/tool-report-outcome/` — named in the freeze packet's read-list — was already
fully deleted by WAVE 5 and is not in the tree; likewise no `pyproject.toml`, workspace, or CI
matrix entry for it survived. The residue was narrower than the packet's inventory implied, and
this addendum says so rather than claiming a larger cleanup than happened.

**Also deleted, as the same dead-by-construction class:** `loop-amplifier-agent`'s
`_emit_completion(..., report_outcome=...)` parameter and its `{"report_outcome": ...}` metadata
branch. WAVE 4 already forced every caller to pass `None`, so the branch could never be taken;
`metadata` is now built as always-`{}` with no parameter that could change that.

**Guard.** `modules/loop-pipeline/tests/test_report_outcome_residue_guard.py` — hermetic, no
network. It AST-parses every live module package (`modules/<m>/<package>/**/*.py`, tests
excluded) and fails naming `file:line` if `report_outcome` appears as an identifier, attribute,
argument, keyword, def/class name, or non-docstring string literal; `bundle.md` and `behaviors/`
are swept for any mention at all. **Comments and docstrings are deliberately permitted** — the
WAVE 4/5 notes in `backend.py`, `status_file.py`, `direct_worker.py` and their neighbours are
the historical record, and rewriting a record is falsification, not de-drift. RED-proofed two
ways: five parametrized cases drive the real detector with reductions of each deleted shape, and
against `main` before this change the same detector names 9 live occurrences
(`agent_session.py:598/900/904`, `loop-amplifier-agent/__init__.py:268/286/318/329/330`).

**Found by the guard, fixed here.** Four live *message* strings still taught the removed tool as
a callable channel — `backend.py`'s prose-recovery warning ("…or call the report_outcome tool"),
its goal_gate fail-closed warning and `failure_reason`, and `worker-parity-kit`'s M3 fixture
prompt. All now name `status.json` / JSON. These were instructions to a model to call something
that does not exist.

**One named residual, deliberately NOT changed.** `backend.py`'s `_synthesize_outcome_marker`
still prefixes an explicit-verdict marker `[report_outcome: …]` (the §25/§35 marker vocabulary
above). Since WAVE 5 that prefix names a call that cannot have happened — `is_explicit` is now
reached only via JSON, `status.json`, or embedded recovery. Changing transcript vocabulary is a
separate call with its own test surface (~8 assertions in `loop-pipeline/tests/test_backend.py`)
and is **out of scope for this ruling**, which was about the ordering barrier. It is exempted in
the guard individually, by exact snippet and with this reason — not by a file-level opt-out —
so it stays visible rather than silently absorbed.

**Retired tests, named per guard-conservation.** Each tested code this change deletes:
`test_batch_with_report_outcome_runs_sequentially` and
`test_batch_without_report_outcome_still_runs_in_parallel` (the latter subsumed by
`test_parallel_when_enabled_and_multiple`, which already asserts `max_in_flight == 2` for an
ordinary batch) in `loop-agent/tests/test_parallel_gating.py`;
`test_successful_report_terminates_the_invocation` and
`test_report_outcome_terminates_even_though_metadata_stays_empty` plus the `_ReportOutcomeDouble`
they drove, in `loop-agent/tests/test_orchestrator_completion.py`. No lifecycle-status,
`turn_count`, parallel-gating, or fail-closed coverage is lost.

---

## 36. Startup Provider Preflight and No-Fallback Profile Resolution (Fail-Loud)

**Credential-alias clarification (2026-11-13, PR #139).** The historical
single-key Gemini description below is superseded: a mapped Gemini profile is
serviceable with either non-empty `GEMINI_API_KEY` or `GOOGLE_API_KEY`, matching
the already-supported client inputs. Unified LLM §2.2 permits the alternate key;
its adjacent programmatic-setup and provider-resolution rules still own actual
credential selection and routing. This is a false-refusal repair to this existing
preflight extension, not permission to choose/forward credentials here. Mounted
providers still own their configuration; profile resolution, other providers,
and presence-not-validity semantics are unchanged.
`modules/loop-pipeline/tests/test_provider_preflight.py` and
`modules/pipeline-runner/tests/test_provider_preflight_drive_engine.py` assert
both aliases, missing credentials, missing profiles, mounted-provider bypass and
cross-provider credential isolation (already indexed under `ESF-007`).

> **depends-on:** none (this closes a fail-open configuration hole; it does not build on or
> narrow any other ledger entry. It is the same fail-closed doctrine as §25 — refuse loudly at
> the earliest static checkpoint instead of degrading silently — applied to provider
> serviceability instead of gate verdicts.)
>
> **upstream action:** not applicable — the canonical spec is silent on provider mounting and
> credential configuration (§4.5 explicitly delegates backend internals to the implementer).
> A startup serviceability preflight and loud profile resolution are implementer-level
> configuration validation; no spec change is needed and community `.dot` files written against
> the canonical spec are unaffected unless they declare a provider the run genuinely cannot
> serve — in which case they previously crashed per-visit or silently ran on the wrong provider.

**Origin (issue #155):** a live `task-runner.dot` run completed its implementation work at
iteration 1, then burned its ENTIRE remaining iteration budget in a crash loop —
`resolve_latest_for: no adapter found for provider 'openai'` — because the `critique_b` node
declares `llm_provider="openai"` (deliberately: dual-family critique) and the environment had no
`OPENAI_API_KEY`. Every round the node crashed; every round the graph re-entered via its
transient-recovery route. Nothing in the run surfaced the cause. Related second mode: with a
provider missing from the `profiles` map, the spawn path silently substituted ANOTHER provider's
profile — a run could report a dual-critic quorum while both critics ran on the same model family.

**What (two changes, one doctrine — a provider misconfiguration costs one clear error at startup,
never a drained budget or a silent substitution):**

1. **Startup preflight** (`loop-pipeline preflight.py`, wired into BOTH engine entry points:
   `PipelineOrchestrator.execute()` and pipeline-runner `drive_engine()`): before the walk
   begins, every node's DECLARED `llm_provider` (explicit attribute or stylesheet-assigned;
   LLM-consuming node types only) is cross-checked against what the run can serve. Unserviceable
   ⇒ `ProviderPreflightError` naming EACH failing node, its provider, and the missing credential.
   Zero nodes execute; zero budget is spent. "Serviceable" is static (no live API call): a
   provider module mounted under that name, or a `profiles` entry whose known credential env var
   (`ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY`) is present. Unknown providers with
   a profile get the benefit of the doubt (nothing to check statically).

2. **No-fallback profile resolution** (`backend.py`): the former
   `self._profiles.get(provider, next(iter(self._profiles.values()), ""))` silently routed a
   node whose provider had no profile onto some other provider's profile. The spawn path now
   fails loud (`ValueError`, terminal in the retry ladder — never a crash loop) naming the node,
   the provider, the mounted profiles, and the credential to set. The tool-loop path never
   consumed a profile and is unchanged.

**Deliberate scope boundaries (documented in `preflight.py`):**

- **Declared providers only.** A node with no `llm_provider` uses the engine default
  (`"anthropic"`); the implicit default is NOT policed by the preflight — policing it would make
  simulation mode (no providers mounted; a documented degraded mode) and mock-provider harnesses
  unreachable. The CLI separately preflights the default provider's credential (`cli.py`).
- **Root graph only.** Nested `dot_file` children are loaded mid-walk; their unserviceable
  declarations fail loud at first execution via change 2 rather than at startup.
- **Injected backends skip the preflight.** `execute(..., backend=...)` is the invoker taking
  responsibility for serviceability (mock backends make no provider claims); the auto-constructed
  backend path — the production path — is always checked.
- **Presence, never validity.** The credential check is `env var is set`, not `key works`; a
  hermetic harness satisfies it with a dummy value. An invalid key still fails at the provider
  call — loudly, per §25's fail-closed doctrine.

**Behavior change (intended):** a graph that previously "worked" by silently running a declared
provider on a different provider's profile now refuses (at startup where statically detectable,
at the node otherwise). Degrading to fewer model families must be an explicit graph/bundle
change — never a silent fallback (issue #155 ruling R6: silent single-provider fallback is the
disease, not a remedy).

**Implementation locations:**

- `modules/loop-pipeline/amplifier_module_loop_pipeline/preflight.py` — the check + refusal
- `modules/loop-pipeline/amplifier_module_loop_pipeline/__init__.py` — orchestrator wiring (step 5b)
- `modules/pipeline-runner/amplifier_module_pipeline_runner/runner.py` — `drive_engine` wiring
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` — no-fallback profile resolution
- `modules/loop-pipeline/tests/test_provider_preflight.py`,
  `modules/pipeline-runner/tests/test_provider_preflight_drive_engine.py` — contract + regression
  tests (including the provider-not-in-profiles class, ruling R5)

*Addendum (2026-08-17): the "never a drained budget" claim above OVERSTATED what change 1
guaranteed, and issue #195 named the residual. A profile is a STRING naming an agent, and the
static definition only asked whether that string was MAPPED — never whether the agent it names
could be RESOLVED. A profile naming an absent agent therefore satisfied "mounted + credential
present", passed the preflight, and then failed at every single spawn
(`AmplifierBackend._run_with_spawn` resolves the profile in exactly one place —
`coordinator.config["agents"]` — and refuses an entry it cannot find). Probed at `37c8f94` on the
#155 graph shape (a failing node on a transient-recovery loop): the run was ACCEPTED at startup
and drained to the engine's 200-step safety bound, executing the unserviceable node 101 times.
Change 1's serviceability definition now has a second, equally static clause: a profile must also
NAME AN ADAPTER THIS RUN CAN RESOLVE. `check_provider_preflight` takes `resolvable_profiles` — for
the spawn backend, the keys of `coordinator.config["agents"]`, the very mapping the spawn path
looks the profile up in — and refuses at startup naming the node, the profile, and what IS
resolvable. It is still a pure config lookup: no spawn, no live call, no side effect. `None` means
"not knowable on this path" (no coordinator, no `session.spawn` — profiles are then never consumed
at all — or a coordinator whose config is not statically inspectable) and skips the clause; it
never means "everything resolves". The credential benefit-of-the-doubt for unknown providers is
NOT extended to it: a profile name is equally checkable for every provider name. Auto-discovered
profiles (§36's own §-neutral extension, issue #196) are resolvable by construction — they ARE the
keys of that agents map — so the clause can never refuse one. Honest residual, stated plainly
rather than re-overstated: this closes the STATICALLY DETECTABLE class only. A profile naming an
agent that exists but whose own provider construction fails inside the spawned child is not visible
to any startup check, and still surfaces per-visit via change 2's terminal `ValueError` — terminal
in the RETRY ladder, which is not the same as terminal at the GRAPH level, and a graph that routes
FAIL onto a recovery loop will still spend its iteration budget on it. Read change 1 as "a
STATICALLY detectable provider misconfiguration costs one clear error at startup", not as a total
guarantee against a drained budget. Also in this change (issue #279, structure not semantics): the
two independent copies of the provider→agent-profile discovery rule — `execute()`'s preflight step
5b and `_build_backend()` — collapse into one `_resolve_profiles(config, coordinator)`, with the
preflight's fail-closed outer handling kept at that call site (a discovery crash yields FEWER
profiles, hence a refusal, never a false accept) and the rot-prone "mirrors `_build_backend()` lines
438-443 exactly" comment replaced by the function reference.
`modules/loop-pipeline/tests/test_profile_resolver_parity.py` pins both call sites to the single
home behaviorally (one monkeypatched resolver must be observed by both in one run), so it is
enforced rather than promised.*

*Addendum (2026-08-17, issue #283): the addendum above wired the new clause into
`PipelineOrchestrator.execute()` only. `drive_engine()` -- the standalone/CLI path, and the
ORIGINAL #155 incident invoker (`attractor run` -> `run_pipeline` -> `drive_engine`) -- kept
calling `check_provider_preflight` with no `resolvable_profiles`, so on that path the clause was
never armed and the key-set-but-adapter-absent class stayed fail-open. The "Implementation
locations" list above named `runner.py` under §36 without that qualification, which read as more
coverage than the path actually had. Probed at `efe9da2` through `drive_engine` on the same #155
graph shape (openai node on a transient-recovery loop, `OPENAI_API_KEY` set, profile
`attractor-openai` mapped, coordinator agents = `attractor-anthropic` only): ACCEPTED at startup,
then drained to the 200-step safety bound -- `Pipeline exceeded 200 steps (safety bound): 4 nodes
x 50` -- with the unserviceable node executed 101 times and 99 real spawns issued for the recovery
node, each failure reading `loop-pipeline recursion guard: agent 'attractor-openai' has
session.orchestrator.module=None`. `drive_engine` now passes the set too, computed by the SAME
shared resolver `execute()` step 5b uses (`_spawn_resolvable_agents(coordinator)`) rather than a
second copy of the rule -- the coordinator is already in scope at that call site, so the answer was
always knowable there; it simply was not asked for. Same fail-closed-when-knowable posture: `None`
still means "not knowable on this path" and still skips the clause (a coordinator with no
`session.spawn` capability never consumes a profile at all, so that path's behavior is unchanged),
and a discovery crash yields the EMPTY set (refuse), never `None`. The set is the key set of
`coordinator.config["agents"]` on the very coordinator object handed to `AmplifierBackend` a few
lines later -- the same mapping `_run_with_spawn` indexes the profile into -- so the preflight can
never judge a different set than the spawn resolves against (the #196 false-refusal failure mode).
The runner's compat gate gained `_spawn_resolvable_agents` as a required engine symbol: it is also
the only available proxy for the `resolvable_profiles` KEYWORD, which a symbol probe on
`check_provider_preflight` cannot see (both landed in the same engine commit, `ccbd89f`).
`modules/pipeline-runner/tests/test_provider_preflight_drive_engine.py` pins both directions on
this path -- the refusal, and the no-false-refusal control (same graph, same credentials, same
profiles map, agent PRESENT -> still runs to success).*

*Addendum (2026-09-07, provider INSTANCE ids): a node declaring
`llm_provider="terra"` -- a real, configured provider INSTANCE on the operator's host
(`amplifier provider list`; `config.providers[].id` in the user's Amplifier settings) -- was
refused at startup by change 1 with "no provider module or profile is mounted for it". The
refusal was mechanically correct and substantively wrong: the engine only ever knew the closed
table of provider MODULE names (`provider_detection.PROVIDER_SPECS`: anthropic / openai / gemini
/ github-copilot / openai-chatgpt) and had never read the user's configured instances at all, so
an address a human types every day resolved to nothing. Measured: node-matrix run
`20260907T043835Z`, rows `ca-terra` and `ca-luna`, both UNROUTABLE in ~5 seconds, zero nodes run.
Spec-silent surface -- the canonical spec says nothing about provider mounting at all (see this
entry's "upstream action" above), and nothing about instance ids in particular; this is therefore
an EXTENSION, stated as one, not a conformance fix.

**What.** A new library, `amplifier_module_loop_pipeline.provider_instances`, reads the SAME
settings files, in the SAME scope order (global `<amplifier-home>/settings.yaml` -> project
`.amplifier/settings.yaml` -> local `.amplifier/settings.local.yaml`), with the SAME
merge-by-identity rule (`id` first, else `module`; nested `config` deep-merged) that the Amplifier
app CLI's `AppSettings.get_provider_overrides()` uses, and expands `${VAR}` placeholders from the
environment first and `<amplifier-home>/keys.env` second -- the same precedence the CLI's
`KeyManager._load_keys` uses. It deliberately does NOT import `amplifier_app_cli`: that package is
not a dependency of this engine, so the import would be an environment-dependent code path that
silently vanishes -- exactly the failure class this entry exists to prevent. The behaviour is
pinned to the CLI's instead, by tests written against the CLI's own on-disk shape
(`modules/loop-pipeline/tests/test_provider_instances.py`).

An instance is mounted ONLY when the run NAMES it -- a node's `llm_provider` (the conservative DOT
scan already used for the github-copilot intent rule) or the run-level `--provider` flag. Mounting
every configured instance on every run would load a dozen provider modules, and probe a dozen
credentials, for a pipeline that asked for none of them. A name that collides with a MODULE name is
left to the module table: that address already resolves, and silently re-pointing it would change
what an existing graph means.

A selected instance is emitted into the synthesized worker bundle in BOTH halves it needs, from ONE
resolved map so they cannot drift: a `providers:` entry carrying amplifier-core's own
`instance_id` remap seam (`amplifier_core._session_init`: the module self-mounts at its canonical
name and core remaps the mount to the instance id) AND a `profiles:` route. Either half alone just
moves the failure deeper -- no profile and `backend.py`'s exact-or-nothing lookup refuses the node
mid-walk; no mounted provider and `loop-agent`'s `providers[llm_provider]` lookup refuses it inside
the spawned child. Instance entries are emitted AFTER the module entries, because a child that
declares no provider falls back to `next(iter(providers))`; prepending one would silently change
the default provider of every node in an unrelated graph.

`--provider` now accepts either address space through one check
(`provider_instances.validate_run_provider`): a module name still requires its credential env var;
an instance id is accepted without it, because the instance carries its own `api_key` in settings
(demanding `OPENAI_API_KEY` for `--provider terra` would refuse a run the host serves fine). An
unresolvable `${VAR}` is left VERBATIM rather than blanked, so a mis-set key surfaces as the
provider module's own loud auth failure naming the literal placeholder, never as a silent empty
credential.

**#155's guarantee is kept, and the message is repaired.** An unserviceable name still refuses at
startup, naming each node -- and the refusal now also names the instance ids that WOULD have
worked, or says plainly that none are configured. The old text listed neither address space, so
the only move it left a reader was to hunt for a typo they had not made.

**Live proof (2026-09-07, `dot-runner run` on a 3-node graph declaring `llm_provider="terra"`,
engine = this branch).** amplifier-core's own log, in the parent session AND in the spawned child:
`Loading provider: provider-openai (instance: terra)` then `Remapped provider 'openai' ->
'terra'`; the synthesized `profiles` map carries `terra: dot-runner-default-agent`; the run
reaches `status=success` where the same graph previously died in ~5s at the preflight.

**Honest residual, and it is not small.** Mounting and routing an instance is not the same as the
node's completion being SERVED by it. In that same live run the child's completion still came back
with Anthropic's usage shape, because the synthesized agent stanza pins its orchestrator
`llm_provider: anthropic` (`modules/pipeline-runner/.../default_worker.py`) and the spawn-time
`orchestrator_config` override lands on the child mount plan's TOP-level orchestrator rather than
that agent's session orchestrator. That is the SAME defect that silently served the module-name
rows `ca-gpt5-{low,medium,high}` on Anthropic in run `20260907T043835Z` -- it is not
instance-specific, it is not fixed here, and it is tracked separately as the declared-provider-
honored defect. This addendum's claim is therefore exactly: an instance id RESOLVES, MOUNTS, and
PASSES PREFLIGHT. It does not yet claim the model behind it served the call.*

*Addendum 2 (2026-09-07, the residual above, closed): an instance id now SELECTS the instance for
the node's completion, and the events NAME who served it.* The addendum above ended on an honest
residual -- mounted and routed is not served -- and the follow-up measurement is worse than it
looked. node-matrix run `20260907T081003Z-verify-provider-instance-routing`, row `ca-terra`, on
the addendum-1 engine: preflight passed, the node ran to completion, and every one of its **142
provider calls was served by Anthropic Sonnet** -- 34.3 minutes and $11.19 spent under a label
that said `terra`. Establishing that took reading Anthropic-shaped usage KEYS
(`cache_creation_input_tokens`) off the events and fitting the cost against two price tables,
because the stream named neither a provider nor a model. Three independent causes, each of which
alone reproduces the misroute.

**1. The node's provider never reached the child.** Fixed separately (Section 46): the per-node
`orchestrator_config` landed on a mount-plan key nothing mounts, so the child ran the synthesized
agent's own `llm_provider: anthropic`. Without that repair none of the rest is observable, which
is why this addendum composes with it rather than duplicating it.

**2. loop-agent could not run an instance id even once it arrived.** The Layer-1 base prompt is
resolved from the mount KEY, and an instance is mounted under an alias no family can be read out
of -- `canonical_provider("terra")` is `None` -- so a correctly resolved, correctly mounted,
correctly routed instance died on `_resolve_base_prompt`'s fail-loud branch instead. The family is
now read off the LIVE mounted provider object (`mounted_provider_module_name`:
`OpenAIProvider.name == "openai"`), which is the provider's own answer to "what am I" and cannot
be spoofed by a mount alias; the same fallback repairs `_resolve_provider_id`'s doc discovery. The
fail-loud branch is NARROWED, never removed -- a mount whose family is genuinely unknowable still
refuses, now naming both the key and the module it reported. Both readers
(`mounted_provider_module_name`, `mounted_provider_default_model`) return `None` rather than guess:
a guessed family is precisely the silent substitution this section exists to remove.

**3. The node's `llm_model` never reached the instance.** Two layers key on two different fields:
amplifier-core remaps the mount from `instance_id`, while amplifier-foundation indexes mount-plan
entries by `id` (`spawn_utils._build_provider_lookup` / `_find_provider_index`) -- and that index
is what a `ProviderPreference` is matched against. `backend.py` sends the node's resolved
`llm_model` as exactly such a preference, so an entry carrying only `instance_id` was invisible to
it: preference silently dropped, instance runs whatever `default_model` its settings file happens
to carry. Both keys are now emitted from the one resolved field, so they cannot name different
things. (The same missing `id` also collapsed the entry under bundle composition's merge-by-
identity rule, which keys on `id` first, else `module`: the instance and its own module entry both
keyed to `provider-openai` and merged into one -- measured live as `No preferred providers found
in mount plan. Preferences: ['terra'], Available: ['provider-openai-chatgpt', 'provider-gemini',
'provider-openai', 'provider-anthropic']`, four entries where five were emitted.)

**Telemetry, and why it is part of the fix rather than a nicety.** `provider:response` carried
`usage` and nothing else, and `provider:request` carried a `model` that was `null` on every event
because `AgentSession` was never passed one. A run could therefore misroute for 34 minutes and
$11 with no reading of its own stream able to say so. Both events now carry `provider` (the mount
key the node addressed), `provider_module` (the family that mount is an instance of) and `model`
-- the same three keys on both, normalized to `None` rather than `""` so "could not determine"
never reads as "known to be blank". This is ADDITIVE: `usage` is unchanged, and Section 26's
persister writes the whole `data` payload verbatim (with its own write-time redaction), so the
keys land in `<logs>/<node>/sessions/<id>/events.jsonl` with no persister change at all.

**Which COPY of the worker runs -- found while trying to prove the above.** The synthesized agent
stanza pinned its orchestrator to `source: git+...@main#subdirectory=modules/loop-agent`. A
`source:` is a lazy-activation hint: foundation fetches that ref into `~/.amplifier/cache/` and
core inserts the fetched path at `sys.path[0]` before importing the entry point. So an engine run
from a checkout -- `uv run --project <checkout> dot-runner run ...`, the shape every evaluation
harness and every lane uses -- spawned its nodes on `@main`'s worker code, not its own, and a
checkout's own worker-side change was structurally unobservable. Measured on this branch: with the
worker-side fix installed in the run's venv, the run still failed with `@main`'s error text (no
"(mounted from module ...)" clause) and its events carried none of the new identity keys. The pin
is also redundant wherever it does harm -- both adapters are UNCONDITIONAL root dependencies (WAVE
6; issue #338 point 2, "a name the CLI advertises must resolve on a fresh install"), so on a
healthy install core's own entry-point discovery finds the adapter (`_load_direct`, reached
because an absent source hint raises `module_sources.ModuleNotFoundError`, the one exception the
loader catches to fall back on). The hint is now emitted only when the adapter is NOT importable,
an abnormal broken-install state where fetching a known-good copy beats failing to mount.

**Live proof (2026-09-07, one-node `dot-runner run` declaring `llm_provider="terra"
llm_model="gpt-5.6-terra"`, engine = this branch).** From the run's own persisted worker stream:

```json
{"event": "provider:request",  "data": {"model": "gpt-5.6-terra", "provider": "terra",
                                        "provider_module": "openai", ...}}
{"event": "provider:response", "data": {"model": "gpt-5.6-terra", "provider": "terra",
                                        "provider_module": "openai",
                                        "usage": {"reasoning_tokens": 140,
                                                  "cache_write_tokens": 5915,
                                                  "cost_usd": "0.0179615", ...}}}
```

OpenAI-shaped usage (`reasoning_tokens` present, no `cache_creation_input_tokens`), the model the
node declared, and the instance id it addressed -- the same three facts that took cost-fitting to
establish before. The addendum-1 residual is therefore closed: an instance id now resolves,
mounts, passes preflight, SELECTS the instance for the node's completion, and says so on the
record.*

*Addendum 3 (2026-09-07, the last two facts a reader still had to infer): the provider events now
carry `provider_instance` and `reasoning_effort` as well, on ALL THREE workers.* Addendum 2 put
`provider` / `provider_module` / `model` on loop-agent's provider events and closed the misroute
question. Two facts were still not on the record, and both were reachable only by inference --
which is the exact failure mode this section exists to remove, applied one level down.

**Was this an instance at all?** A reader had to compare `provider` against `provider_module` AND
know the naming-variant rule: `provider-openai` differs from `openai` and is NOT a configured
instance, while `terra` differs and IS one. That rule lives in `canonical_provider` and nowhere a
reader of an events file can see it. `provider_instance` now states it outright --
`provider_instance_id(mount_key, module_name)`: identical names are not an instance, a name that
`canonical_provider` resolves back to the same family is a naming variant and not an instance,
anything else is the instance alias, and either half unknown yields `None` rather than a guess.
A pipeline's `llm_provider` attribute can now be joined to what served it without the reader
reimplementing an engine-internal rule.

**At what effort?** Nowhere on the stream at all. `reasoning_effort` reaches the model on
`ChatRequest.reasoning_effort` and appeared on no event, so the node-matrix rows that vary effort
across an otherwise identical workload could be told apart only by trusting the matrix file --
not the run's own evidence. The same model at `high` and at `low` is a different price and
latency regime, so a cost read without it is unattributable. It is now reported from the same
`self._config` the request is built from, and a node that declared none reports `None`, never a
default it did not ask for.

**Both workers, one vocabulary.** `loop-amplifier-agent` bridges the hosted runtime's
`llm:response` into the canonical `provider:response` (Section 26 addendum 2); that bridge now
stamps the same five keys. The provider MODULE's own report of what it is (`payload["provider"]`)
outranks the adapter's request for it -- their disagreement IS the misroute signal, so the
request can only ever be the fallback for a module that reported nothing. `provider:request` is
still NOT bridged: the hosted runtime emits its own, and re-emitting would double every row's
call count. So the parity contract binds `provider:response` -- the event usage and cost ride on,
and the only provider event both workers own; loop-agent carrying identity on its request too is
a strict bonus, checked for agreement rather than required.

**The `direct` worker too, so the vocabulary is not per-worker.** `llm-direct` already emitted
`provider` and `model` on its own provider events; it now emits the same five. Two of them are
structurally fixed there, and that IS the honest answer rather than a placeholder:
`provider_module` equals `provider` (a pure unified-llm client addresses an SDK adapter by name --
there is no mounted amplifier provider module underneath it to be a different thing, which is
exactly why `SUBSCRIPTION_ONLY_PROVIDERS` cannot be served on that path at all), and
`provider_instance` is always `None` (configured instances are an amplifier-core mount-time
concept; nothing here can be mounted under an alias). Its parity harness supplies
`provider_events` from the real emission path rather than declaring the row absent.

The instance rule is DUPLICATED in the two adapter packages rather than imported: they are
independent modules and neither may depend on the other at runtime. The shared contract is
therefore pinned executably, not structurally -- `worker_parity_kit.suite`'s new
`telemetry_provider_identity` TARGET row drives BOTH workers through the SAME assertion, so the
two copies cannot drift apart silently.

**The parity row is itself the point.** The kit's README already recorded that its
`telemetry_session_id` row "stayed green through TWO total, silent, end-to-end breaks" -- its
probe config is `{}`, so it clears a no-crash bar and observes nothing, and a row that observes
nothing cannot fail. The `ca-terra` misroute is the third break in that family. Closing it
worker-side while leaving the parity row blind would have repeated the mistake, so the new row
reads the turn's own `provider:response` payloads back off `TurnResult.provider_events` and
asserts all five keys are present, agree across the turn, and echo the declared effort. A harness
that cannot see its provider events FAILS the row, naming `declared_absences` -- it never passes
by default. Its non-vacuity proof (`AnonymousTelemetryBrokenWorker`) replays the measured
`20260907T081003Z` payload verbatim: a usage block, and no answer to who served it.

**Live proof (2026-09-07, the SAME one-row matrix as addendum 2, engine = this branch).** From
the run's own persisted worker stream:

```json
{"event": "provider:response", "data": {"model": "gpt-5.6-terra", "provider": "terra",
                                        "provider_instance": "terra",
                                        "provider_module": "openai",
                                        "reasoning_effort": "high",
                                        "usage": {"cache_read_tokens": 79084,
                                                  "cache_write_tokens": 15115,
                                                  "reasoning_tokens": 370,
                                                  "cost_usd": "0.0604263", ...}}}
```

Read end to end off one line, with nothing inferred: an OpenAI-family provider module, mounted as
the configured instance `terra`, calling `gpt-5.6-terra` at `high` effort, for six cents.

Run: `20260907T165503Z-verify-provider-identity-telemetry`, engine `ca42910`, the SAME one-row
matrix as addendum 2. **39 of 39** `provider:response` events carried identity, and the harness's
RESULTS row now reads the answer instead of the ask:

```
| variant  | worker       | provider/model      | effort | served by                  | src   | ... |
| ca-terra | coding-agent | terra/gpt-5.6-terra | high   | openai/terra/gpt-5.6-terra | event | ... |
```

`provider/model` is the DECLARATION, `served by` is the run's own evidence, and the two are
computed independently on purpose -- on `20260907T081003Z` the same declaration column read
`terra/gpt-5.6-terra` while Anthropic served every call. A `served by` derived from the
declaration could never have shown that; this one is derived only from the events, and `src`
names which evidence produced it on every row.

**Implementation locations:**

- `modules/loop-agent/amplifier_module_loop_agent/agent_session.py` -- `provider_instance_id`,
  `_provider_identity`
- `modules/loop-amplifier-agent/amplifier_module_loop_amplifier_agent/__init__.py` --
  `_provider_instance_id`, `_attach_child_session_telemetry`'s `_bridge_llm_response`
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/direct_worker.py` -- `_identity`
- `modules/worker-parity-kit/worker_parity_kit/{protocol,suite,doubles,broken_worker}.py` --
  `TurnResult.provider_events`, `telemetry_provider_identity`, `FakeProvider`,
  `AnonymousTelemetryBrokenWorker`
- Tests (all RED-proofed):
  `modules/loop-agent/tests/test_provider_instance_child_selection.py` (section 5),
  `modules/loop-amplifier-agent/tests/test_child_session_telemetry.py` (identity section),
  `modules/worker-parity-kit/tests/test_broken_worker_meta.py`;
  the row itself runs against all three workers via each module's own
  `tests/test_worker_parity.py`


### Addendum 4 (2026-09-07): the shipped pipelines run on a configured INSTANCE, not on `gpt-5`

**Standing owner policy, recorded here because a policy nobody can cite is a
policy that drifts:** *"I don't ever want to use gpt-5 again -- we should be
using `gpt-?.?-terra` or `gpt-?.?-luna` only, update that wherever it
exists."* `terra` and `luna` are configured provider INSTANCES in the sense
addendum 1 above defines -- `config.providers[]` entries carrying an `id`, both
of module `provider-openai`, differing in `base_url` / `default_model` /
`reasoning_effort`.

**What changed.** The two shipped graphs this repo owns each had exactly one
node pinning the OpenAI family, both written the same way:

| graph | node | was | now |
|---|---|---|---|
| `.github/capsule-pipeline/feature-capsule.dot` | `critique` | `llm_provider="openai", llm_model="gpt-[5-9]*"` | `llm_provider="luna"` |
| `.github/capsule-pipeline/task-runner.dot` | `critique_b` | `llm_provider="openai", llm_model="gpt-[5-9]*"` | `llm_provider="luna"` |

**The dual-FAMILY property these pins exist for is untouched.** `luna` is an
instance OF `provider-openai` (`ProviderInstance.canonical_module ==
"openai"`), so the judge is still a different model family from the Anthropic
maker -- which is the whole point of the pin, and the degradation issue #155
named. What changed is the endpoint and the model, not the independence.

**No `llm_model`, deliberately.** The instance's own `default_model`
(`gpt-5.6-luna`) stands -- entry 43's *"letting the module default stand is a
supported, working configuration"*, and the spawn path tolerates a missing
model by design (`backend.py:399-400` -> `_resolve_concrete_model` returns
`None` unchanged). Two consequences, both wanted:

1. **One home for the model id.** It lives in the settings entry that defines
   the instance, not in a `.dot` that can drift from it.
2. **`critique` no longer resolves a model catalog at spawn.** The glob it
   carried was what made it the ONE node forcing live catalog resolution --
   fire 9's trigger (upstream run 31760312250, `No module named
   'unified_llm._cost'` raised while spawning, 11.97ms, no session). That
   trigger is retired; the SPAWN-class vs RAN-BUT-UNRULED routing it motivated
   is KEPT, because an engine can still raise at spawn for other reasons.

**Cost, measured, not asserted** (fixed stack, node-matrix run
`20260907T164521Z-axes`): `luna` 4.3 min / $0.08 per node visit, `terra` 8.0
min / $7.39, both `red_ok`; the retired `gpt-5` high-effort pin 43.6 min.
`luna` is the default choice for a pin picked without row-specific evidence.

**CI routing -- an instance is only addressable if the settings the run READS
declare it.** `provider_instances.settings_scope_paths` reads
`$AMPLIFIER_HOME/settings.yaml`, then `<cwd>/.amplifier/settings.yaml`, then
`<cwd>/.amplifier/settings.local.yaml`. A GitHub runner has none of the three,
so each invoking workflow's preflight step now WRITES the first one, into the
default home (`~/.amplifier/settings.yaml`) -- outside `$GITHUB_WORKSPACE` on
purpose, so it can never dirty the subject tree `nonvacuity_gate` resets and
re-proves. The file carries `${OPENAI_API_KEY}` / `${OPENAI_BASE_URL}`
placeholders verbatim; no secret VALUE is ever on disk. Repo secrets required:
`OPENAI_API_KEY` (pre-existing) and `OPENAI_BASE_URL` (new), the latter also
registered with `scrub_secrets.py` through its own `SCRUB_WATCH_ENV`
extension point so a new secret in the run's environment does not open an
unscrubbed evidence channel.

**Preflight is NOT weakened to make CI pass.** The issue-#155 provider
preflight still refuses to start when `luna` cannot be resolved and mounted,
and still names the instances that ARE configured (addendum 1's message).
Verified both ways against both real graphs. The workflow-level secret check
runs FIRST only so a missing secret is visible before the run's budget is
spent, never instead of the engine's own check.

**What was deliberately NOT changed, and the one open call for the owner.**
`backend.py`'s `_PROVIDER_DEFAULT_MODEL_PATTERN` still maps the `openai`
provider MODULE to the family glob `gpt-5.*[0-9]` (entry 42, spec section 8.5
rung 4; `contracts/engine-surface.v1.md:89` states the same table). That is the
ENGINE's spec-conformant default for *any* user's graph that declares
`llm_provider="openai"` with no model -- unified-llm spec section 2.9's "GPT-5+
series" -- not a model choice this repo makes for itself. Re-pointing it would
be a divergence from the vendored nlspec under `AGENTS.md`'s hard bar, would
change behaviour for every downstream graph, and is out of this change's
scope. The policy is instead enforced where this repo does choose: no SHIPPED
graph may declare the bare `openai` module, guarded by
`.github/capsule-pipeline/test_model_policy.py`. **If the owner wants the
engine default re-pointed too, that is a separate, ledgered decision.**

**Implementation locations:**

- `.github/capsule-pipeline/feature-capsule.dot` -- `critique`
- `.github/capsule-pipeline/task-runner.dot` -- `critique_b` (this node's body
  is therefore no longer byte-identical to its upstream source commit; the
  divergence is dated in the file's own header timeline)
- `.github/workflows/feature-specify.yml`, `.github/workflows/capsule-implement.yml`
  -- the `preflight` step writes the instance definition; every step handling
  run evidence gains `OPENAI_BASE_URL` + `SCRUB_WATCH_ENV`
- Docs/hints re-pointed off `gpt-5` examples: `README.md`,
  `modules/loop-pipeline/amplifier_module_loop_pipeline/{backend,preflight}.py`,
  `modules/pipeline-runner/amplifier_module_pipeline_runner/provider_detection.py`,
  `modules/loop-agent/amplifier_module_loop_agent/environment.py`
- Test (RED-proofed against the pre-change files: 5 tests, 10 subtest failures
  before, 0 after): `.github/capsule-pipeline/test_model_policy.py`, run by
  CI's existing `capsule-pipeline-scripts` job

**Deliberately left verbatim** (this is a record, not a sweep):
`contracts/external/*` is upstream canonical text; dated measurement records
(`runner.py`'s `5562a78` probe transcript, this section's own addendum 2/3
rows, `docs/designs/REVIEW-pipelines-2026-09.md`, `task-runner.dot`'s history
timeline) record what WAS and are not rewritten; hermetic test fixtures that
pin the engine's documented `openai` family default must keep naming it or
they stop testing it.

### Addendum 5 (2026-09-07): `capsule.dot` -- the last gpt-5 route retired, and `author` pinned by measurement

Addendum 4 above left ONE pair alone by design (`capsule.dot` /
`capsule-specify.yml` -- a concurrent lane owned those bytes), and the guard it
shipped carried an explicit hole saying so. This closes it, and adds the one
pin that graph never had.

**Why the glob survived a `gpt-5` sweep.** `capsule.dot`'s `critique` declared
`llm_provider="openai", llm_model="gpt-[5-9]*"`. A literal `grep gpt-5` does
not match `gpt-[5-9]*`, so the node that most needed re-pointing was the node
least likely to be found. The guard now asserts on the ATTRIBUTE, not on a
spelling, which is why a future glob cannot hide the same way.

| graph | node | was | now |
|---|---|---|---|
| `.github/capsule-pipeline/capsule.dot` | `critique` | `llm_provider="openai", llm_model="gpt-[5-9]*"` | `llm_provider="luna"` |
| `.github/capsule-pipeline/capsule.dot` | `author` | *(no provider declared -- engine's implicit Anthropic default)* | `llm_provider="luna", reasoning_effort="high"` |

**The `author` pin is a measurement, not a preference.** Addendum 4's cost rows
were k=1 per arm; one sample proves no quantifier, and this is the pin every
capsule run spends its budget through. k=3 per arm on the fixed node-matrix
workload (capsule `author`, issue #64 round 1, subject pinned at `e6781cf6`,
engine `a27ab61`, `20260907T194732Z`/`20260907T200231Z-k3-author`):

| arm | red_ok | wall (s) | $ per visit |
|---|---|---|---|
| `luna` @ high | **3/3** | 392.0 / 283.2 / 326.6 | 0.193 / 0.180 / 0.246 |
| `terra` @ high | **3/3** | 379.4 / 272.4 / 331.6 | 2.792 / 2.002 / 3.114 |

Winner rule (owner): `red_ok` 3/3 first, then wall, then dollars. Both arms went
3/3. **Wall did not separate them** and the honest reading says so out loud:
mean favours `terra` by 6.1 s, median favours `luna` by 5.0 s, and the
within-arm spread (109 s / 107 s) is ~18x the between-arm difference -- a 1.8%
gap inside that much noise is not a signal. The rule therefore falls through to
dollars, where the arms are not close: **$0.206 vs $2.636 per visit, 12.8x**.
`luna` takes the pin.

**`medium` was probed and REFUSED by the evidence** (k=1,
`20260907T201716Z-luna-medium`): 87.8 s, $0.03 -- 3.8x faster and 8x cheaper
than the high rows -- and the gate it produced is **GREEN AT BASE**
(`green_on_main`), i.e. a capsule that does not catch the defect it exists for.
`red_ok` is the bar every arm had to clear before wall or dollars were even
read; a cheaper effort has to earn the pin, and this one did not. One sample,
so it quantifies nothing -- it is a reason not to take the cheap option
unmeasured, not a proof that medium can never work.

**OPEN CALL FOR THE OWNER -- the judge and the maker are now one family.**
A judge pin exists so the critic is INDEPENDENT of the maker. Until this
addendum that held here by accident of the default: maker Anthropic (implicit),
judge OpenAI. With `author` on `luna`, **both** are mounts of module
`provider-openai`, and the charter line this graph rests on -- *"nothing with a
measured miss record gets acquittal power over an executed result"* -- is no
longer satisfied by the pins alone. Nothing pretends otherwise: the collapse is
stated in `capsule.dot` at the `author` node and **guarded**
(`test_model_policy.py::JudgeFamilyCollapseIsNeverSilent`), pinned in BOTH
directions -- a collapse without the note fails, and a note without the collapse
fails too, so a stale acknowledgement cannot teach a future reader something
false. The test forbids SILENCE, not the state; which pin is right is the
owner's call.

- **Recommendation: re-point `critique` to an Anthropic INSTANCE.** It restores
  judge != maker while KEEPING the cheap maker -- `author` on the Anthropic
  default measured $11.13 per visit (`20260907T043835Z`) against $0.21 here,
  53x. Judge visits are the rarer of the two.
- The alternative -- leave `author` unpinned -- keeps independence and forfeits
  that 53x.
- Either way it is one attribute, and it is ledgered when it moves.

**CI routing and the secret that is deliberately NOT provisioned.**
`capsule-specify.yml`'s `preflight` now writes `~/.amplifier/settings.yaml`
defining `luna` (placeholders only; no secret VALUE reaches disk), exactly as
addendum 4's two workflows do, and `OPENAI_BASE_URL` is registered with
`scrub_secrets.py` via `SCRUB_WATCH_ENV` on all three scan/scrub/gate steps.
The runner today carries `ANTHROPIC_API_KEY`, `CAPSULE_PR_TOKEN` and
`OPENAI_API_KEY` -- it does **not** carry `OPENAI_BASE_URL`. That is left
FAILING LOUD on purpose: preflight refuses naming the missing secret before a
multi-hour budget is spent, and it neither weakens nor stands in for the
engine's own #155 provider preflight. **Action required by the owner: add
`OPENAI_BASE_URL` as a repo secret** before the next `capsule-specify` run.

**Implementation locations:**

- `.github/capsule-pipeline/capsule.dot` -- `critique` (re-pointed), `author`
  (pinned + the dated collapse note)
- `.github/workflows/capsule-specify.yml` -- `preflight` writes the instance;
  every evidence-handling step gains `OPENAI_BASE_URL` + `SCRUB_WATCH_ENV`
- `.github/capsule-pipeline/test_model_policy.py` -- the `capsule.dot` ->
  `capsule-specify.yml` row addendum 4 left a note to add, plus the new
  `JudgeFamilyCollapseIsNeverSilent` guard. RED-proofed: all 5 pre-existing
  tests fail against the pre-change bytes (each naming this pair), and the new
  guard fails in both of its directions when either half is removed.

### Addendum 6 (2026-09-07): `OPENAI_BASE_URL` is OPTIONAL configuration, read from an Actions variable

Addendum 4 registered `OPENAI_BASE_URL` as a **required repo secret**, and
addendum 5 left the preflight refusing until an owner provisioned it. Both are
superseded by an owner ruling of the same date, on two counts:

1. **Optional.** An endpoint override is not a credential, and the OpenAI
   module's own default endpoint is the right one for `luna` unless somebody
   deliberately points it elsewhere ("the default should have been fine"). The
   preflight therefore refuses ONLY on a missing `OPENAI_API_KEY`; with no
   endpoint set it writes the instance with **no `base_url` key at all** and
   says so in the step log. It never writes `base_url: ${OPENAI_BASE_URL}`
   with nothing behind it -- the settings file carries placeholders verbatim to
   provider-mount time, so an unresolvable one would be dialed as a literal
   endpoint, which is strictly worse than the module default.
2. **Not a secret.** It is a repository **variable**: every step that passes it
   reads `${{ vars.OPENAI_BASE_URL || secrets.OPENAI_BASE_URL }}` -- variable
   first, same-named secret only as a fallback for an org that already
   provisioned it that way. `SCRUB_WATCH_ENV` still names it on every
   scan/scrub/gate step, which costs nothing when it is empty:
   `_watched_literals`'s `MIN_LITERAL_LEN` floor drops a zero-length value, and
   it must -- an empty literal matches at every position and would redact every
   byte of the evidence it touched.

The #155 guarantee is unchanged: an unaddressable instance still refuses to
start, as loud as before.

**Implementation locations:**

- `.github/workflows/capsule-specify.yml`, `feature-specify.yml`,
  `capsule-implement.yml` -- the `preflight` step's two-branch settings write;
  every `OPENAI_BASE_URL` env reference moved to the vars-then-secrets form
- `.github/capsule-pipeline/test_model_policy.py` --
  `PreflightStillFailsLoud` now executes the shipped preflight three ways (no
  credential / credential only / both) and `BaseUrlIsAVariableNotASecret` pins
  the vars-first read. RED-proofed: 9 failures against the pre-change workflow
  bytes
- `.github/capsule-pipeline/test_optional_base_url.py` (new) -- an empty
  watched value contributes no scrub literal, a real one still does
- `.github/capsule-pipeline/README.md` -- the two-secrets-one-variable table

---

---

## 37. Bundle Composition: Always-On Guidance, Agent Registration, and Ref-Free Same-Repo Sources

> **This entry is a pure ADDITION in an area the canonical spec does not address.** Nothing
> here changes graph semantics: no parser change, no node/edge/attribute vocabulary change, no
> routing, verdict, retry, or budget behavior change. The change is entirely in how the
> *Amplifier bundle* that hosts this engine mounts its own guidance surfaces into interactive
> sessions and how it references its own modules and skills.
>
> **depends-on:** none
>
> **upstream action:** not applicable — this entry is a pure addition in a spec-silent area,
> not a divergence (`upstream action:` is required only when an entry's banner states the
> behavior DIVERGES from the canonical spec). There is nothing to propose upstream: the
> canonical spec defines the coding agent and pipeline runtime, not the packaging of a host
> platform's bundle.

### Why the spec's silence is not a signal here

The canonical spec specifies what the agent and the pipeline **do** — the graph, its execution
tiers, edge selection, the verdict contract, budgets. It is silent on how a host platform mounts
guidance into an interactive session, because that is not the artifact it governs; a
spec-conformant engine is equally conformant whether its bundle serves 0 tokens of always-on
guidance or 800. The silence is a scope boundary, not a prohibition, and this repo's
`docs/QUALITY_PROTOCOL.md` §3 reaches this far on purpose: *"examples, guidance surfaces and
process changes are classified by it too."* Hence this entry, filed under the Uncharted /
extension tier.

The guidance surfaces themselves (`context/pipeline-awareness.md`, `context/dot-reference.md`,
`agents/attractor-expert.md`, `skills/attractorify/`) already shipped and already paid their own
tolls. This change does not add doctrine; it makes the shipped bundle actually **serve** the
doctrine on the documented install path, where measurement showed it served none of it.

### What changed

1. **Root `bundle.md` gained a `context:` key.** A new `context/attractor-awareness.md`
   (3,246 bytes / 796 cl100k tokens) is now always-on for sessions composed from the root bundle:
   the objective-first trigger and the say-the-names rule, the three-question test, the
   never-clause (the self-report gate is the named anti-pattern), the authoring tripwire
   (consult the expert; `dot-reference.md` is the attribute vocabulary; always `attractor lint`),
   and a pointer block. Before this, `bundle.md` had **no `context:` key at all** and a standard
   `amplifier bundle add git+…@main` install served **zero** always-on guidance.
2. **`agents/attractor-expert.md` is registered.** It was previously referenced by no `agents:`
   YAML anywhere — a 20 KB knowledge file no composition ever loaded. It now carries its own
   mount plan in frontmatter (`session.orchestrator` = loop-agent, Layer-1 =
   `context/system-attractor-expert.md`) and is registered as `attractor:attractor-expert` by
   both `behaviors/attractor-core.yaml` and root `bundle.md`. The inline expert dict in
   `behaviors/attractor-core.yaml` is gone: one expert, one definition.
3. **Same-repo `git+…@main` self-pins became ref-free** wherever foundation's resolution
   semantics allow it (10 of 44): `tools:`/`hooks:` module sources → relative (`../modules/X`),
   and the skills registration → `"@attractor:skills"`. A self-pin at `@main` makes a **branch
   install serve main's bytes**, which is what made branch regression-testing of guidance
   impossible. The remaining 34 are all `session.orchestrator` sources and are **kept
   deliberately**: foundation resolves those against the *composed root's* base_path — the app's
   own bundle directory in a real session — so no relative path written here can reach this
   snapshot, and there is no namespaced module-source form. Measured, not assumed: a build that
   made them relative failed to start in a clean DTU install (`loop-agent: File not found:
   .../amplifier_app_cli/_bundle/behaviors/modules/loop-agent`). Each kept pin carries a comment
   with that measurement so it is not "fixed" later.

### Additive and non-interfering: a spec-conformant graph behaves identically

- **Zero engine-module code changed.** The diff touches `bundle.md`, `behaviors/`, `bundles/`,
  `profiles/`, `agents/`, `context/`, `docs/`, and this file. No file under
  `modules/*/amplifier_module_*/` is modified.
- **Every pipeline composition's served content is unchanged.** The new always-on context is
  placed **root-only**, never in `behaviors/attractor-core.yaml` — which flows into every
  pipeline LLM node. A pipeline node's composed context is byte-identical to before.
- **The flipped sources serve identical bytes.** A relative source resolves inside the same
  snapshot the pin used to fetch, at the ref that was installed; for an `@main` install the
  bytes are the same bytes.
- **Asserted behaviorally.** The guidance eval's `exemplar-01-sloppy-routable` and
  `exemplar-02-honest-redirect` scenarios execute the shipped objective runner through real
  pipeline compositions; both were re-run against this change as the non-interference proof.
- **The conformance matrix and its runner are untouched** (`specs/conformance/attractor-matrix.yaml`,
  `modules/loop-pipeline/tests/test_spec_conformance_matrix.py`). Nothing here is a normative
  statement about graph semantics, so no matrix row is owed: the coverage tripwire requires rows
  for DIVERGES entries, and this is not one.

Design record and probe evidence:
[`docs/designs/2026-08-15-composition-fix.md`](../docs/designs/2026-08-15-composition-fix.md),
including §8's "two resolution classes" finding — the empirical reason the self-pin sweep is
split rather than blanket.

*Addendum (2026-08-18): change 3 above made the skills registration ref-free, but left it declared
only in root `bundle.md` — and change 2's reasoning ("registered by both `behaviors/attractor-core.yaml`
and root `bundle.md`", so every composition gets it) was never applied to skills. The measured
consequence is the same shape as the defect this entry exists to fix, one surface over: a
behavior-only install composes `behaviors/attractor-core.yaml` and never the root, so it registered
`tool-skills` **not at all** and delivered **zero skills** — while still registering
`attractor-expert`, whose guidance directs the reader to `/attractorify`. The pointer shipped
without the destination. `behaviors/attractor-core.yaml` now declares the identical
`"@attractor:skills"` entry, so the behavior stands on its own. This stays inside this entry's
"additive and non-interfering" envelope: no engine module changed, and a pipeline node's composed
content is byte-identical (`tool-skills` mounts a session tool; no LLM-node context is added).
Composing the root is unchanged and **measured** unchanged — foundation merges `tools:` by module id
and de-duplicates list-valued config, so base and head both resolve to one `tool-skills`
registration naming `"@attractor:skills"` exactly once.*

---

## 38. Unknown Node Shape Hard-Fails at Dispatch (No Default-Handler Fallback)

> **This extension DIVERGES from canonical spec §4.2.** Canonical spec §4.2 "Handler
> Registry" (`attractor-spec-canonical.md:603-607`, `:628-629`) resolves a node in three
> steps — explicit `type`, shape-based resolution (§2.8), then "3. **Default handler** (the
> codergen/LLM handler)" — so a shape outside §2.8's finite table falls through and runs as a
> full LLM session. Our engine instead refuses at dispatch: `HandlerRegistry.get()` raises
> `ValueError` naming the offending shape, the node id, the complete supported-shape list, and
> the remedy (`shape=box` for an LLM node). See `SPEC_CONFORMANCE.md` ATX-13 for the ledger
> entry and conformance-matrix row `ATX-M-F01` for the executable assertion.
>
> **depends-on:** none
>
> **upstream action:** declining, reason: `strongdm/attractor` has had no commits since
> 2026-03-17, has issues disabled, and its own open community spec-correction PRs (#9, #10)
> have sat unmerged for 4+ months — filing there would not land. The divergence is tracked
> here instead.

### The decision

**Keep the raise. A shape selects an execution class; an unrecognized shape must not silently
select the most powerful one.** (Maintainer's standing doctrine applied — Compatibility
doctrine rule 4; decision closes issue #234, F1.)

The named safety property: **no silent execution-class substitution.** A node's shape decides
*who* executes it — a human gate (`hexagon`), a shell command (`parallelogram`), an LLM session
(`box`), a no-op terminal (`Mdiamond`/`Msquare`). Under the spec-literal fallback, any
unrecognized shape — in practice a typo'd semantic shape — silently re-classes the node as a
full LLM session that then reports SUCCESS. The failure is invisible by construction: the run
goes green while the wrong class of thing executed.

The measured evidence that the spec-literal behavior actually failed:

- **The recorded incident (PR #19, commit `aa44fca`).** `shape=diamond` — a *canonical* §2.8
  shape — was missing from the engine's table, and the then-spec-literal
  `SHAPE_TO_HANDLER.get(shape, "codergen")` ran conditional routing points as full codergen
  LLM sessions, silently, until the optimize_bundle investigation caught it. The fallback did
  not merely tolerate a typo; it masked a missing canonical handler for the engine's own
  dispatch table. That commit removed the fallback deliberately ("any unrecognized shape
  (typo, spec mismatch, future shape) would silently run as a full LLM agent").
- **Measured on current main (in-process, no LLM).** Lint emits **zero ERROR diagnostics**
  for a typo'd shape (`deploy [shape=parallelgram, tool_command="./deploy.sh"]` → 0 ERRORs),
  so dispatch is the only tripwire that can catch it. Under spec-literal resolution, the probe
  typos `parallelgram`, `hexagonn`, `Mdaimond`, and `trapezium` all land on codergen: a typo'd
  human-approval gate becomes an unattended LLM node; a typo'd tool node runs an LLM session
  instead of `./deploy.sh`, with `tool_command` silently ignored and the prompt falling back
  to the node label. The lint layer's own message for that node — "LLM node 'deploy' has no
  prompt" — is the reclassification happening live (`validation.py` still classifies with the
  spec-literal fallback for diagnostic purposes; dispatch does not).

The divergence is loud in exactly the doctrine's sense: the refusal names the shape, the node,
the full valid set, and the fix. The spec-literal behavior is the quiet resolution toward
"success" that doctrine rule 4 exists to prevent — same decision shape as §33 (no-matching-edge
hard-fail) and §36 (no-fallback profile resolution), and the same biography as ATX-11: correct,
load-bearing, and (until now) undocumented.

**What conforming would cost, stated honestly.** The fallback is not purposeless: it makes
unmapped decorative shapes (e.g. `shape=ellipse` for a cosmetic LLM node) runnable. A
canonical-conformant graph doing that is refused here. The cost is bounded: the refusal is
loud with a one-line fix, and an explicit `type=` attribute still works with *any* shape —
every decorative rendering remains achievable conformantly (`type=codergen` +
whatever shape the author likes). Weighed against green runs executing the wrong class of
node, the bounded loud refusal wins.

**No behavior change in this entry.** The engine has behaved this way since PR #19; this entry
and ATX-13 record the decision that was made, not a code change.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/__init__.py` —
  `HandlerRegistry.get()`: the unknown-shape `ValueError` (names shape, node id, supported
  set, remedy) and the unregistered-handler-type `ValueError` (engine misconfiguration)
- `modules/loop-pipeline/tests/test_no_silent_fallback.py` — the behavior contract (raise,
  message contents, and the regression guard that every §2.8 shape still dispatches)
- `specs/conformance/attractor-matrix.yaml` row `ATX-M-F01` + its probe in
  `modules/loop-pipeline/tests/test_spec_conformance_matrix.py` — asserts both halves: the
  refusal occurs AND the spec's fall-through does not, so silently un-diverging fails CI
  naming this entry

---

## 39. `reasoning_effort` Has No Engine-Injected Default (Appendix A's `"high"` Does Not Hold)

> **This extension DIVERGES from canonical spec §2.6 and Appendix A.** Canonical spec §2.6
> (`attractor-spec-canonical.md:162`) and Appendix A (`:2020`) both give `reasoning_effort` a
> default of `"high"`. Our engine injects no default at any layer: a node that omits the
> attribute (and matches no `model_stylesheet` rule and no profile setting) reaches the
> provider with **no reasoning parameter at all**, so the provider's own documented default
> governs. See `SPEC_CONFORMANCE.md` ATX-14 for the ledger entry and conformance-matrix row
> `ATX-M-F04` for the executable assertion.
>
> **depends-on:** none
>
> **upstream action:** declining, reason: `strongdm/attractor` has had no commits since
> 2026-03-17, has issues disabled, and its own open community spec-correction PRs (#9, #10)
> have sat unmerged for 4+ months — filing there would not land. The divergence is tracked
> here instead.

### The decision

**Keep unset-as-unset. The engine never injects a cost- and behavior-bearing LLM parameter the
author did not write; explicit resolution surfaces (node attr → `model_stylesheet` → profile)
are the only sources of a value.** (Decision closes issue #234, F4.)

The named safety property: **no hidden engine default on a provider-mode-switching surface.**
On this engine's shipped provider wiring, `reasoning_effort` is not a mild tuning dial — any
set value switches request *modes*. An engine-injected `"high"` on every node that omitted the
attribute would mean, measured from the shipped adapters:

- **Anthropic** (`unified_llm/adapters/anthropic.py:449-467`): flips every request into
  extended-thinking mode — `thinking={enabled, budget_tokens=16000}` — and **force-overrides
  `temperature` to 1.0** ("Override any caller-specified value; the constraint is absolute"),
  silently rewriting the sampling behavior of every Anthropic node in every community graph.
  Where `max_tokens` is small the budget is silently clamped or thinking silently skipped
  (`max_tokens <= 1024`) — a defaulted "high" that sometimes means "nothing" is a second
  silent substitution on top of the first.
- **OpenAI** (`unified_llm/adapters/openai.py:446-447`): forwards `reasoning={"effort": ...}`
  whenever set — the adapter comments "for o-series models" but nothing gates it by model, so
  a baked-in default sends reasoning parameters to non-reasoning models on every node: live
  400s for graphs that run clean today (the same unconditional-request-shape failure class
  ULM-16 hit live).
- **Gemini** (`unified_llm/adapters/gemini.py:344-351`): `ThinkingConfig(thinking_budget=16000)`
  on every call.
- **Cost**: a 16000-token thinking budget per node call as the *engine's* default, imposed on
  every existing graph that never asked for it. `ULM-7` shipped effort→budget wiring
  live-proven and deliberately **"only when explicitly set"** at the client layer; a
  loop-pipeline default of `"high"` would defeat that decision wholesale from above.

Why the absence is honest rather than a hidden default: a hidden default would be the engine
*writing a value the author cannot see* into the request. This is the opposite — the engine
writes **nothing**. The direct-LLM path sends no reasoning field
(`backend.py`/`__init__.py`: `node.attrs.get("reasoning_effort")` → `None` → adapters send
nothing), the spawn path *omits the key entirely* ("Omitting a key lets the child orchestrator
use its own default", `backend.py` orchestrator_config), and the request actually sent is
inspectable in `Response.raw` (ULM-5). Nothing resolves toward success: no outcome, status,
routing, or gate decision is affected — the author's request reaches the provider exactly as
authored. The spec's own design agrees about where this control belongs: §8's
`model_stylesheet` exists to "centralize model selection so that individual nodes do not need
to specify `llm_model`, `llm_provider`, and `reasoning_effort` on every node"
(`:1449`, `:1561`) — and that surface works here (`* { reasoning_effort: low }` resolves onto
nodes; verified in-process). What does not exist is an unconditional engine constant
underneath it.

**What conforming would cost, stated honestly.** A community author who read Appendix A and
*relied* on omitted-means-high gets shallower provider-default reasoning here — a real, silent
under-delivery relative to the spec's promise. The cure for that author is one stylesheet line
(`* { reasoning_effort: high }`), which this engine honors on every node. The reverse cure —
un-breaking every graph that a baked-in "high" would have flipped into extended-thinking /
temp-1.0 / reasoning-param-400 territory — does not exist. Asymmetric costs; the divergence
takes the recoverable one.

**No behavior change in this entry.** The engine has behaved this way since the attribute was
wired; this entry and ATX-14 record the decision, not a code change.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/graph.py` — `Node.reasoning_effort:
  str | None = None` (promoted attr; no parser default)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` +
  `__init__.py` — `node.attrs.get("reasoning_effort")` passed through as-is on the direct-LLM
  path; spawn path's orchestrator_config drops `None` keys entirely
- `modules/loop-pipeline/amplifier_module_loop_pipeline/stylesheet.py` /
  `transforms.py` — the explicit resolution surface (`model_stylesheet`), which sets the value
  only when a rule matches
- `docs/DOT-AUTHORING-GUIDE.md` node-attribute table — documents the real default (none;
  provider decides) instead of repeating the spec's `high`; pinned two-sided by
  `modules/loop-pipeline/tests/test_doc_consistency.py` (D-243)
- `specs/conformance/attractor-matrix.yaml` row `ATX-M-F04` + its probe in
  `modules/loop-pipeline/tests/test_spec_conformance_matrix.py` — asserts unset stays unset
  through parse *and* transforms, so a silently-introduced default fails CI naming this entry

---

## 40. Worker Registry: `worker=` Node Attribute and Selection Policy

> **depends-on:** §12/§13 (fidelity=full continuity realization this registry's `direct`
> worker now shares uniformly with the spawn path), §25 (`is_explicit` / fail-closed
> goal-gate), §35 (`report_outcome` precedence — the registry's admission bar for a new
> worker).
>
> **upstream action:** not applicable — identical footing to §35's own banner. Canonical
> §1.4 fixes the delegation point exactly here: "What that backend does internally is
> entirely up to the implementor" (`attractor-spec-canonical.md:58`), and canonical §4.5
> fixes the outer boundary this program never moves: `CodergenBackend.run(node, prompt,
> context) -> String | Outcome` (`:711-715`). A named worker registered BELOW that boundary
> is implementor-level mechanism inside the delegated space, exactly the precedent §35
> already established ("spawned-agent outcome transport... is implementor-level semantics
> inside the canonical backend contract, not a divergence from it"). There is nothing to
> propose upstream.

**What:** Two additive surfaces, both defaulted and both optional for any spec-conformant
`.dot` file:

1. A per-node **`worker=`** attribute selecting which registered worker executes that node,
   e.g. `worker="direct"`. Read via `node.attrs.get("worker")` — no grammar change, no new
   BareValue production.
2. A run-level **worker-selection default**, read from orchestrator config
   (`orchestrator_config["worker"]`, e.g. `PipelineOrchestrator`'s `config["worker"]`, which
   `_build_backend` threads into `AmplifierBackend(..., default_worker=...)`).

**Selection precedence** (highest to lowest), implemented in
`AmplifierBackend._resolve_worker_name`:

1. The node's own `worker=` attribute, if present.
2. The run-level `default_worker`, if configured.
3. Today's capability-fallback chain, unchanged: `"spawn"` if `session.spawn` resolved for
   this run, else `"direct"`.

An unrecognized `worker=` value (or an unrecognized `default_worker` at construction time)
raises `ValueError` naming every known worker — **never a silent fallback**. "Known workers"
is the registry's registered names (today: only `"direct"`) plus the reserved sentinel
`"spawn"`, which is not a registry entry at all (see below).

**The registry, and what it does not manage.** A new `amplifier_module_loop_pipeline.workers`
package holds a `WorkerRegistry` mapping **names** to `Worker` objects, plus the `Worker`
protocol itself: stateless per node visit — `(prompt, context, replayed_history)` in,
`(output, outcome)` out. A worker never receives `graph`/`incoming_edge` — the adapter
(`AmplifierBackend`, still the canonical §4.5 `CodergenBackend` implementation registered as
`ctx.backend`; the outer seam is untouched) resolves fidelity, applies the §5.3 rule-6 resume
degrade, and hands the worker its already-replayed history (node-exchange granularity, §12).
This phase ships exactly one registered worker, `"direct"` — the merge of the former
`AmplifierBackend._run_with_tool_loop` and the standalone `DirectProviderBackend` class (both
now gone; see `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/direct_worker.py`
for the asymmetries the merge resolved). `"spawn"` — the hosted `session.spawn` path — is a
reserved name the adapter recognizes directly, **not** a `WorkerRegistry` entry: the registry
keys names bound to a Python `Worker` instance, and there is no single such instance for
"whichever agent orchestrator module a spawned profile happens to name" (`loop-agent`,
`loop-amplifier-agent`, or an `attractor-agent-*` profile) — that identity is resolved
entirely by the pre-existing `profiles` map and bundle composition, untouched by this entry.

**`llm_provider` reverts to meaning ONLY provider.** Before this entry, a node's declared
`llm_provider` did double duty on the spawn path: selecting a provider AND, via the
`profiles` map, indirectly naming the agent (hence the worker). That map is unchanged and
keeps working as a compat layer for as long as it has consumers — it is not extended, and
`worker=` does not replace it, they are orthogonal: `llm_provider` picks the model family;
`worker=` (or the run-level default) picks the execution mechanism.

**The honest §1.4 tension.** Canonical §1.4 states: "The pipeline definition (the DOT file)
does not change regardless of backend choice." A `worker=` node attribute is in visible
tension with that sentence — a DOT file author who wants a specific mechanism for one node
now has a way to say so in the file. The resolution is not to argue the tension away: a
community `.dot` written to the canonical spec **never needs the attribute** — it is
defaulted at every level, and the run-level default (item 2 above) is the primary control
surface for an opinionated layer that wants to pin a worker without touching individual node
attributes. This satisfies `SPEC_CONFORMANCE.md` compat-doctrine rule 3 ("additive and
non-interfering") — the attribute only adds reachable behavior a conformant graph never
exercises unless its author opts in.

**Compatibility:** Additive and non-breaking, verified by RED-proven pinning tests:

- A zero-attribute, zero-config run resolves the SAME worker as before this entry
  (`tests/test_worker_selection.py`'s default-unchanged proofs): spawn present → the spawn
  path; spawn absent → the `direct` worker (`_build_backend` now always constructs
  `AmplifierBackend`, never a second backend class — see the merge note above — but the
  *observable routing* is unchanged).
- `clone()`/`close()` are registration-time guarantees on every registered worker
  (`WorkerRegistry.register` refuses a worker missing either), closing the silent
  `hasattr`/`getattr`-guard gap the former `DirectProviderBackend` left open
  (`handlers/__init__.py`'s branch clone, `__init__.py`'s finalize path).
- `human.gate.text` injection, `response_schema` (EXT-23), and
  `provider:{request,response,error}` events are uniform across every path that reaches the
  `direct` worker — the former asymmetry (`DirectProviderBackend` alone lacked gate-text
  injection) is closed by construction: `_build_backend` constructs ONE adapter class in
  every case, and gate-text injection happens once, in the adapter, before either path.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/worker_protocol.py` — the
  `Worker` protocol
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/registry.py` —
  `WorkerRegistry`
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/direct_worker.py` —
  `DirectWorker`, the merged `direct` worker
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` — `AmplifierBackend`:
  `_resolve_worker_name` (selection precedence), the registry it owns, and the `_run_with_spawn`
  / `_run_with_tool_loop` dispatch
- `modules/loop-pipeline/amplifier_module_loop_pipeline/__init__.py` — `_build_backend`
  (constructs the ONE adapter in every case; threads `orchestrator_config["worker"]`)
- `modules/loop-pipeline/tests/test_worker_registry.py`,
  `tests/test_worker_selection.py`, `tests/test_direct_worker_merge.py` — the registry,
  selection-precedence, and merge-asymmetry contract tests
- `modules/loop-pipeline/tests/test_worker_parity.py` — this repo's own worker-parity-kit
  admission for the `direct` worker (see `modules/worker-parity-kit/README.md`)


> **Dated rename note (2026-08-30, maintainer ruling, branch `feat/fail-loud-worker-names`):**
> the user-facing worker NAMES this section documents are renamed, band-aid-rip style, NO
> alias for the old name: `direct` -> `llm-direct` (it is the bare loop on the
> unified-llm-spec client, `specs/unified-llm-spec.md`) and `loop-agent` -> `coding-agent`
> (it implements the coding-agent-loop nlspec, `specs/coding-agent-loop-spec.md` -- one of
> the three StrongDM specs this bundle vendors). `amplifier-agent` is unchanged. The
> `WorkerRegistry` registration key, the CLI `--worker` choices/help, every "Unknown worker"
> error's listed names, the default-worker synthesis, README/docs, and the node `worker=`
> attribute's accepted values all use the NEW names as of this note. The MODULE directory
> `modules/loop-agent` and its Python package `amplifier_module_loop_agent` are internal and
> UNCHANGED -- only the worker NAME moved. For one release, an old name fails loud with a
> `renamed: '<old>' -> '<new>'` clause in its Unknown-worker error
> (`workers.registry.RENAMED_WORKER_NAMES`) -- this is an error-message migration hint, not a
> functioning alias, and is expected to be deleted outright after that window. The same PR
> made the default-worker ladder's broken-install case FAIL LOUD instead of silently
> degrading to `llm-direct` (formerly `direct`) with a stderr notice -- see this file's own
> Sec1 (`AmplifierBackend`) and `amplifier_module_pipeline_runner.default_worker.resolve()`;
> that degraded-fallback code path and its dedicated test coverage are deleted, not merely
> reworded.

> **Addendum (dated 2026-08-31, fix/library-seam-default-worker, maintainer ruling: "ONE
> behavior on both seams -- fail loud, never silently degraded"):** the CLI-only fix above
> left the LIBRARY seam (`amplifier_module_pipeline_runner.runner.run_pipeline`/
> `resume_pipeline` -- e.g. microsoft/amplifier-app-wiki-weaver's `from
> amplifier_module_pipeline_runner import run_pipeline`, called with no `bundle=` and no
> worker choice) with none of this ladder: a bare call hardcoded `resolved_worker =
> "llm-direct"`, so a spawn-path graph ran silently on the TEXT-ONLY worker (no tool loop --
> proven live: 137 iterations / 16 minutes of paid LLM calls in a 2026-08-30 DTU before the
> step bound). `run_pipeline`/`resume_pipeline` now gained a `worker=` parameter mirroring
> `--worker` exactly (`"llm-direct" | "coding-agent" | "amplifier-agent"`, unknown names fail
> loud downstream, retired names fail loud immediately with the rename hint), and a bare call
> (no `worker=`, no `bundle=`) applies the SAME default ladder as the CLI's bare `dot-runner
> run` -- amplifier-agent, unconditionally, via the identical internal synthesis
> (`default_worker.py`'s `_resolve_or_raise`, now shared verbatim by both seams through a new
> `resolve_for_library` entry point). `worker=` and the pre-existing `bundle=` (an explicit,
> caller-supplied bundle reference) are now mutually exclusive -- passing both raises
> `ValueError` immediately, replacing the prior silent-override behavior (an explicit
> `worker=` used to win outright over a loaded bundle's own declared default with no
> complaint). The ONE deliberate divergence from the CLI: a fail-loud case on the library seam
> raises `default_worker.WorkerResolutionError` (a normal, catchable exception) rather than
> calling `sys.exit(1)` -- a library caller's host process must never be killed out from under
> it. Explicit `bundle=` callers (the pre-existing mechanism) are completely unaffected.
> Implementation: `runner._resolve_worker_and_bundle_defaults` /
> `runner._reject_worker_and_bundle_both_given` (`modules/pipeline-runner/
> amplifier_module_pipeline_runner/runner.py`); `default_worker._resolve_or_raise` /
> `default_worker.resolve_for_library` (`modules/pipeline-runner/
> amplifier_module_pipeline_runner/default_worker.py`).

---

## 41. Status-File Contract Read Side: `status.json` as a Spec-Native Verdict Channel (Conformance Restoration)

> **depends-on:** §25 (fail-closed goal-gate outcomes), §35 (report_outcome spawn transport)
>
> **upstream action:** not applicable — this closes a READ-side gap in our own implementation of
> a mechanism the canonical spec already specifies; there is nothing to propose upstream.

### Conformance gap found

Canonical spec §4.5 (line 709): *"Status file: The handler writes `status.json` in the stage
directory with the Outcome fields serialized as JSON. This file serves as an audit trail and
enables the status-file contract: external tools or agents can write `status.json` to
communicate outcomes back to the engine."* Appendix C (lines 2053–2078): *"Each non-terminal node
writes a `status.json` file in its stage directory. This file drives routing decisions and
provides an audit trail,"* followed by the envelope (`outcome`, `preferred_label`,
`suggested_next_ids`, `context_updates`, `notes`).

Both citations describe a two-way contract: the engine writes `status.json` as its own audit
record, AND an external tool or agent can write one to communicate a verdict back. Before this
entry, only the WRITE half existed (`engine.py: _write_node_status`,
`handlers/codergen.py: _write_status`) — nothing ever read a node-written `status.json` back.
A fixture proved this empirically: a tool node (`parallelogram`, exit code 0) and a codergen node
(backend returning a plain string) each wrote a contradicting `status.json` directly into their
own stage directory; the engine recorded the handler-derived outcome in both cases and the
file was silently ignored (for the codergen path, the handler's own unconditional final
`write_status(stage_dir, outcome)` — spec §4.5 step 5 — actively clobbered the external write
moments later). This is the READ direction of the contract the spec's own words require; it was
a gap in our implementation, not a documented divergence, so this entry is a **conformance
restoration**, not a new behavior.

### What this extension does

`amplifier_module_loop_pipeline/status_file.py` (`read_status_override`) re-reads a node's stage
directory `status.json` after handler execution and, when it diverges from the Outcome the
handler already returned, treats it as the winning verdict:

- **Divergence-gated, not unconditional.** The override applies only when the file's parsed
  envelope differs from what the handler already returned (`status`, `preferred_label`,
  `suggested_next_ids`, `context_updates`, or `notes`). `CodergenHandler` already writes its OWN
  `status.json` mirroring its own returned Outcome as its §4.5 audit-trail step; re-reading an
  identical file is a no-op. Divergence is the actual signal that something OTHER than the
  handler's own routine write touched the file — the "external tool or agent" scenario §4.5
  names. This is also why `is_explicit` is never retroactively flipped for an ordinary
  plain-prose, non-goal_gate codergen response (see the §25 interaction below).
- **Wired at two points.** `retry.py: execute_with_retry()` checks after every attempt (covers
  `ToolHandler` and any handler with no internal status.json write of its own — the file, if
  present, is unambiguously external). `handlers/codergen.py: CodergenHandler.execute()` ALSO
  checks, immediately before its own default-outcome write (both the Outcome-return and the
  string-return paths) — otherwise the handler's own spec-§4.5-mandated final write would
  clobber an external write that landed during `backend.run()` before the handler ever sees it.
- **Freshness floor.** Mirrors `must_write.py`'s convention: the file's mtime must postdate the
  node's execution-start wall clock, so a stale file from an earlier attempt/iteration is never
  picked up as if just written.
- **Malformed ⇒ loud FAIL, never silent.** Invalid JSON, non-object JSON, a missing/invalid
  `outcome` field, or a wrong-typed `preferred_label` / `context_updates` / `notes` fails the node
  (`is_explicit=True` FAIL) regardless of what the handler returned — a broken contract is a
  definitive signal, mirroring §27's `must_write=` fail-closed treatment. `suggested_next_ids` is
  validated only as "a list" (not "a list of strings"): §34 already gives `edge_selection.py`'s
  `_coerce_suggested_id` a documented int/float coercion policy, and re-validating item types
  here would duplicate — and could conflict with — that decided policy. The `outcome` field
  accepts every `StageStatus` value including `"skipped"`, even though Appendix C's illustrative
  comment only lists four: the engine's own writers already serialize `"skipped"` as a normal
  value, and rejecting it here would treat a handler's own routine audit-trail write (e.g. an
  upstream-skip-propagated node) as malformed.

### Precedence — §25's fail-closed ladder, and ordering vs §35's `report_outcome`

A node-written `status.json` is added to §25's producer-classification table as an **explicit**
verdict mechanism: a node/external process directly writing its own structured status file is
exactly as unambiguous as a tool's exit code or a `report_outcome` call (both already `True` in
that table). A divergent, well-formed override therefore carries `is_explicit=True` and CAN
satisfy a `goal_gate=true` node's gate (`engine.py: _check_goal_gates()` requires
`is_success AND is_explicit`) even when the same node's LLM response is bare, non-verdict prose
that §25 would otherwise fail-close to RETRY. This is intentional: Appendix C's own words say a
status.json "drives routing decisions," unqualified by whether the node also emitted a verdict
through the LLM response channel.

Ordering against §35 (`report_outcome` spawn transport): a `report_outcome` verdict is folded
into the handler's returned Outcome BEFORE `handler.execute()` returns — by the time
`read_status_override` runs, any `report_outcome` verdict is already reflected in
`handler_outcome`. A node-written `status.json` that still diverges at that point is a STRICTLY
LATER, out-of-band correction, and wins. Positioned end-to-end: `status.json` (filesystem,
spec-native, Appendix C) is the OUTERMOST, last-mile channel; `report_outcome` (in-process tool
call, §35) sits inside it. This does not retire or reorder §35 itself — `report_outcome` remains
the primary, richer channel for a spawned child (it is available mid-conversation, before the
child's final turn); `status.json` is the coarser, filesystem-level fallback the canonical spec
itself sanctions for tools and agents with no access to the Python `Outcome` return value or the
`report_outcome` tool call at all (e.g. a bare shell `tool_command`). A full retcon of §35 (e.g.
routing `report_outcome` itself through this same file-based channel) is a separate, larger item
and is explicitly NOT done here — `report_outcome` is unchanged.

### Compatibility

Additive and non-interfering (`SPEC_CONFORMANCE.md` compat-doctrine rule 3): a conformant graph
whose nodes never write `status.json` themselves observes IDENTICAL behavior (the override is
divergence-gated and a no-op with no file present). The full `loop-pipeline` suite (2206 tests)
passes unchanged; three RED-only regressions surfaced during development (int-coerced
`suggested_next_ids` already governed by §34, and `"skipped"` already used by the engine's own
writers) were fixed to match existing decided policy, not worked around.

### Implementation locations

- `modules/loop-pipeline/amplifier_module_loop_pipeline/status_file.py` — `read_status_override()`
  (new module)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/retry.py` — `execute_with_retry()`, checked
  every attempt, before the `must_write=` check
- `modules/loop-pipeline/amplifier_module_loop_pipeline/handlers/codergen.py` —
  `CodergenHandler.execute()`, checked immediately before each of its two default-outcome
  `_write_status()` calls; `_write_status()` additionally now writes the canonical `preferred_label`
  key (Appendix C) alongside the pre-existing `preferred_next_label` alias
- `modules/loop-pipeline/amplifier_module_loop_pipeline/engine.py` — `_write_node_status()`, same
  additive `preferred_label` key
- `modules/loop-pipeline/tests/test_status_file_contract.py` — RED-proof (fixture fails without
  the read side, passes with it), goal_gate interaction (SF-006/SF-007), and unit-level
  `read_status_override()` coverage
- `specs/conformance/attractor-matrix.yaml` — row `ATX-M-041`

### WAVE 4 cross-reference (2026-08-29)

The read side described in this section was, before WAVE 4, reachable only by a node/tool that
already knew its own stage directory (a `tool_command`'s own `$PWD`-relative write, or the
CodergenHandler's own audit-trail write). WAVE 4 adds the missing WRITE-side reachability for a
SPAWNED child: `amplifier_module_loop_pipeline.status_contract` tells the child the exact absolute
path, so this section's `read_status_override` now has a spawned-agent producer to read back from,
not just a tool/direct-worker one. See Sec 35's dated RETCON note above for the full account and
`modules/loop-pipeline/tests/test_status_file_contract.py`'s `test_sf009_spawn_node_status_json_override_wins`
(and the `SF-010`/`SF-011` compat/precedence pins) for the spawn-path proof.

### Freshness-floor cross-reference (2026-09-06, issue #67)

This section's own freshness floor — "a stale (pre-existing) file whose
mtime does not postdate `node_start_wall`" — carried the same
resolution-mismatch defect as §27's, and with the same nondeterministic
signature: on a whole-second-granularity filesystem a `status.json` the
node really did write during this execution is stamped *before*
`node_start_wall` and is silently discarded as a stale leftover, so the
node's explicit verdict never reaches the engine at all. Both floors now
evaluate through `amplifier_module_loop_pipeline.freshness`. See **§27.1**
for the mechanism, the exact bound of the tolerance, and what it costs.

---

## 42. Per-Provider Default Model for `llm_provider`-Alone Nodes (Direct Path, Spec §8.5 Rung 4)

### 2026-11-18 — Ratified SDK-direct OpenAI default disposition

The contract owner/maintainer ratified the exact C5.5 replacement in
[the preserved proposal](../contracts/engine-surface.v2-gpt62-default-candidate.md)
at reviewed commit `53d61d9d0b092448a2073cef9f68554d1c93bcaf`, SHA-256
`1250faf79e28fba990835f6584b655f1f096cddfd5aed1d078ef0e9c05e29c0e`.
[The separate dated receipt](../contracts/engine-surface.ratification-gpt62-20261118.md)
records the exact owner response, answer provenance and scope. This subsequent
decision supersedes the pending-ratification status in the historical entry and
proposal below without rewriting their bytes or claiming frozen v1 contains
the amended wording.

**Governing disposition:** on the SDK-direct implicit OpenAI path, prefer listed
`gpt-6.2-sol`, then `gpt-6.2-astra`, then `gpt-6.1-sol`, then `gpt-6-astra`,
then the existing stable GPT-5 selector. The actual generation adapter supplies
availability; worker/adapter-local caching never becomes a durable checkpoint
pin. Empty/error/no-match listing fails before generation, and generation
failure does not substitute another model. Explicit IDs/globs, stylesheet
precedence, other providers, spawned defaults and durable records are unchanged.

**Intentional compatibility cost:** unchanged unpinned DOT, including an unpinned
resumed run, can rediscover a different model with different output, latency
and cost. In particular 6.2 Astra precedes 6.1 Sol, not a cheapest-model rule.
Pin `llm_model` for model reproducibility; do not claim reasoning-item reuse
across model changes or rewrite history to force it.

Canonical attractor §8.3–§8.5 preserves explicit/stylesheet priority and leaves
this default rung to the implementor. Unified-LLM §2.9 prefers newer available
models while keeping its catalog advisory and old/unknown explicit IDs valid.
Neither spec selects this exact order: this is an owner-ratified implementor
policy, not a canonical-spec divergence. Frozen v1, prior completion-identity
proposal/ratification, this proposal and ledger bytes remain unchanged.
Passing mixed static/runtime, existence-indexed ledger probes is not
ratification. Protected review, CI, manager-owned merge, release and live
adoption remain separate; this entry supplies none of those effects.

The 2026-11-17 entries and original shipped-default table below are historical
baselines; their GPT-5-only and pending-decision wording is not the disposition
of this ratified amendment.

### 2026-11-17 — Unratified SDK-direct default amendment candidate

The review branch now contains a candidate implicit OpenAI preference for
listed `gpt-6.2-sol`, then `gpt-6.2-astra`, then `gpt-6.1-sol`, then
`gpt-6-astra`, then the existing stable GPT-5 selector. Its exact proposed
C5.5 wording, compatibility cost, migration and verification boundaries are
in [the separate proposal](../contracts/engine-surface.v2-gpt62-default-candidate.md).
The frozen v1 and the already ratified, unrelated completion-identity proposal
remain byte-identical. The preparation request is not maintainer ratification.
**Do not integrate this candidate as conformance to current frozen C5.5.**
Passing unchanged existence-indexed ledger probes is not such a disposition.

The live list is obtained from the actual generation SDK adapter; the selected
default is cached per worker/adapter, with same-adapter branch clones sharing
the cache. Fresh workers and distinct lazy-created clone adapters discover their
own availability. Empty/error listings never invent a model and generation
failures never trigger model substitution. This does not change explicit IDs,
opt-in globs, other providers, spawned-worker defaults or checkpoint fields.

### 2026-11-17 — Exact GPT-6.2 SDK request compatibility, default unchanged

Explicit `gpt-6.2-sol` and `gpt-6.2-astra` IDs already pass through unchanged.
The SDK OpenAI adapter already uses Responses for complete/stream, as required
by unified-llm canonical §2.7; §5.6/§5.10 tool-call/result continuation remains
unchanged. No new transport, model catalog, guessed prices, worker outcome,
checkpoint or attempt-accounting surface is introduced.

The exact two GPT-6.2 IDs now diagnose explicit unsupported sampling/logprobs
and `none`/`minimal` reasoning settings before dispatch, including settings
supplied via provider options or SDK `extra_body`. SDK omission overrides
remain omissions, not invalid sampling settings. Unspecified settings stay
omitted. Other effort values remain provider-validated; this is not a claim
about the full supported effort enum. Unknown IDs and old explicit pins
remain pass-through per unified-llm §2.9.

Basis: [GPT-6.2 migration guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra),
[Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol),
[Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra).
Offline tests exercise real worker/generate/SDK requests with HTTP fixtures,
stream dispatch, tool-call/result continuation and unchanged history input.
They do not establish account availability, live model success or reasoning
item reuse. Explicit/stylesheet precedence remains canonical attractor §8.5.

**In the separate exact-support checkpoint `a72d50c2`, the implicit OpenAI
default remains `gpt-5.*[0-9]`, as frozen C5.5 specifies.** The amendment
candidate above is not part of that checkpoint's delivery. Changing the
production default still requires its own owner decision; neither this entry
nor passing ledger probes ratifies a frozen contract amendment.

**Classification: implementor-level, NOT a spec divergence.** Canonical spec §8.5 /
Appendix A already name this exact rung — "4. Handler/system default" — as reserved for
the implementor; the spec text names no concrete default models. This entry documents
which content this engine puts in that rung; it does not extend or diverge from spec
text (contrast entry 39, which *does* diverge from an Appendix A default value). No
`SPEC_CONFORMANCE.md` row is added for the same reason.

**depends-on:** none

**The gap (maintainer ruling, LANE D):** `llm_provider` is an nlspec-level node property
(§2.6/Appendix A: `llm_provider` … "auto-detected") and must be honored **spec-first** so
a community `.dot` author is never surprised. Before this entry, a box node that set
`llm_provider=openai` (or `anthropic`/`gemini`) with no `llm_model` died on the direct
path: `_resolve_model()` (`backend.py`) raised unconditionally whenever `llm_model` was
unset, regardless of which provider was declared. Model *choice* remains on
`model_stylesheet` (§8, the spec's own hook) — this entry only fills the terminal rung
that previously always failed loud.

**What shipped:** `_PROVIDER_DEFAULT_MODEL_PATTERN` (`backend.py`) maps `anthropic` /
`openai` / `gemini` to a family token/glob (never a literal, rotting model id — the old
`_DEFAULT_MODELS` table this repo already deleted once, see
`test_profile_no_default_model.py`), resolved **live** via the pre-existing
`unified_llm.resolve_latest_for` machinery (the same path an author gets today from
writing `llm_model=sonnet`). Per unified-llm spec §2.9: "Implementations should default
to the latest available models when no model is specified by the caller" —
`get_latest_model()`/live resolution is the mechanism the spec itself names for this.

| Provider    | Default token | `stable_only` | Why |
|-------------|----------------|---------------|-----|
| `anthropic` | `sonnet`       | `True`        | Existing family token; matches the spec's own §8.6 model_stylesheet example (`* { llm_model: claude-sonnet-4-5; llm_provider: anthropic; }`). |
| `openai`    | `gpt-5.*[0-9]` | `True`        | Current flagship generation (unified-llm spec §2.9: "GPT-5+ series"). Anchored to end in a digit so tier-suffixed siblings (`-mini`, `-codex`) cannot outrank the bare release under the resolver's version-sort — verified empirically: a bare `gpt-5*` glob against `["gpt-5.2", "gpt-5.2-mini", "gpt-5.2-codex"]` picks `gpt-5.2-mini` (wrong). |
| `gemini`    | `gemini-3*pro*`| `False`       | Current flagship generation is the Pro tier (unified-llm spec §2.9: "Gemini 3.1 Pro Preview"). The provider's own current top model is itself `-preview`-named, so the resolver's default `stable_only=True` would filter out every candidate and always raise. |

**Precedence preserved and documented** (spec §8.5 / Appendix A, unchanged rung order):

1. Explicit node `llm_model` attribute — highest precedence (unchanged).
2. `model_stylesheet` rule — already resolved onto `node.llm_model`/`node.attrs` by
   `stylesheet.py`'s `apply_stylesheet` transform *before* `_resolve_model` ever runs, so
   it transparently outranks rung 4 with no code change needed here.
3. Graph-level default — not implemented by any layer today (unchanged; out of scope).
4. **NEW** — per-provider default model-family token (this entry), replacing the
   previous unconditional fail-loud, gated on the node having an **explicit**
   `llm_provider` (raw DOT attribute or stylesheet-resolved — both promote onto
   `node.llm_provider`). A node with **neither** `llm_model` nor `llm_provider` set is
   deliberately left unchanged (still fails loud) — the ruling's surprise-case is an
   author who wrote `llm_provider=` alone, not a fully bare node.

Malformed/unknown providers (no entry in the table) still fail loud, naming the provider
and the known-defaults set — never a silent guess.

**Scope boundary (ruling, honored verbatim):** provider-module integration is untouched
— `unified-llm-client`'s native provider set (`anthropic`/`openai`/`gemini`) is the
complete set this entry covers, by ruling. Model-*role* routing (stylesheet rules keyed
by a semantic role rather than shape/class/id) is explicitly OUT of scope — a future
stylesheet convention, not this entry.

**Spawn path:** unchanged. `AmplifierBackend.run()`'s spawn branch (`backend.py:363-365`)
already tolerates a `None` model (the spawned agent profile / provider_preferences own
that default separately); this entry does not touch it, verified by the full
loop-pipeline suite passing unchanged (spawn-path tests included) after this change.

**Compatibility:** Additive on the direct path only. The three RED-proof unit tests that
previously pinned "provider set, no model → raise" for anthropic/openai/gemini
(`test_profile_no_default_model.py`) are updated in this same change to pin the new,
sanctioned behavior instead (they demonstrably fail against the pre-entry code and pass
after) — this is the exact behavior the maintainer ruling commissions, not an
accommodation of an unrelated regression. The genuinely-bare-node case
(`test_resolve_model_raises_without_explicit_model`) is intentionally left pinned,
unchanged. `docs/DOT-AUTHORING-GUIDE.md` — the file entry 39 documents its
`reasoning_effort` row in — is **not present in this repo**
(`test_doc_consistency.py`'s own skip reason: "opinionated-layer content stayed in
amplifier-bundle-attractor, DESIGN-repo-split.md S3.1"), so this table is documented here
and in `backend.py`'s own docstrings/comments instead.

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` —
  `_PROVIDER_DEFAULT_MODEL_PATTERN`, `_resolve_model` (rung 4 fallback),
  `_default_model_stable_only`, `_resolve_concrete_model` (new `stable_only` parameter)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/direct_worker.py` —
  `DirectWorker.run` threads `stable_only` from the rung-4 table only when `llm_model`
  was not explicit
- `modules/loop-pipeline/tests/test_profile_no_default_model.py` — updated RED-proofs
  (provider-alone now resolves; genuinely-bare node still raises; unknown provider still
  raises)
- `modules/loop-pipeline/tests/test_llm_provider_alone_default_model.py` — end-to-end
  `DirectWorker.run()` RED-proofs: provider-alone per provider, full precedence ladder
  (explicit node model / stylesheet model both beat the rung-4 default), unknown-provider
  loud

---

## 43. Ledger Entry for PR #32: Graph-Level `$name` Param Resolution at Parse Time (`max_pipeline_duration`)

> **depends-on:** §21 (`$param`/`${key}` variable expansion) — this entry adds a second,
> deliberately narrower substitution surface alongside it, not a replacement.
>
> **upstream action:** not applicable — canonical spec is silent on both a `--param` CLI
> mechanism and graph-level duration attributes generally; this is a pure addition in a
> spec-silent area, not a divergence.

**What:** `dot_parser.parse_dot()` now accepts an optional `params: dict[str, str]` argument.
When a **graph-level DURATION attribute** (today, only `max_pipeline_duration`) holds a value
that is a bare `"$name"` token (the entire stripped attribute value, not a substring or an
embedded reference), the parser substitutes `params[name]` for it and then parses the result
exactly as if that value had been written literally. Any other value (already an int, or a
plain duration/int string) parses unchanged — this is a strict superset of the prior coercion.

**How this differs from §21's `$param`:** §21's substitution is node-level (prompts /
`tool_command`), resolves at **execution time** from `context.get("graph.params_values")`
(`transforms.expand_variables`), and — consistent with "simple string replacement, not a
templating engine" — has no documented fail-loud contract for a missing key. This entry's
substitution is graph-level only, resolves at **parse time** (before any model call), and is
declarative-only by design: a `$name` token whose name is absent from the supplied `params`
raises `ValueError` immediately, naming the missing `--param`. There is no shell-style default
for a missing param and none is planned — an absent fuse value must never silently become "no
fuse" or a surprising built-in constant. The two mechanisms are intentionally independent:
node-level `$param` expansion is completely unaffected by this argument.

**Why:** The lane workflows' `.dot` graphs (`capsule.dot`, `feature-capsule.dot`,
`task-runner.dot`) need their wall-clock fuse (`max_pipeline_duration`) to vary by invocation
(`workflow_dispatch`'s `max_duration` input, honoring the GitHub-hosted 6h job cap) without
hand-editing the graph file per run, while still failing loudly — before any model call burns
budget — if the caller forgets to supply the param.

**Compatibility:** Fully backward-compatible. A graph whose `max_pipeline_duration` is already
a literal int or a plain duration/int string is unaffected whether or not `params` is passed
(RED/GREEN-proofed both directions: a graph without a `$`-token parses unchanged with an empty
or absent `params`; a graph with a `$name` token requires the matching `--param` or fails loud
pre-model-call). Callers that never pass `params` see identical behavior to before this PR,
**except** for a graph that already carries a bare `$name` token in this attribute — such a
graph now requires `params` to resolve it (previously `int("$name")` raised `ValueError` too,
just with a less specific message naming the coercion, not the missing `--param`).

**Implementation locations:**
- `modules/loop-pipeline/amplifier_module_loop_pipeline/dot_parser.py` — `parse_dot()`,
  `_ParseContext.params`, `_resolve_graph_duration_attr()`, `_GRAPH_PARAM_TOKEN_RE`
- `modules/loop-pipeline/amplifier_module_loop_pipeline/remote_dot.py` —
  `load_remote_or_local_graph()` threads `params` through to `parse_dot()`
- `modules/pipeline-runner/amplifier_module_pipeline_runner/runner.py` — `_load_graph()` /
  `drive_engine()` thread `params` through from the CLI's `--param` mapping
- `.github/capsule-pipeline/{capsule,feature-capsule,task-runner}.dot` — first consumers,
  `max_pipeline_duration="$max_duration"`
- Tests: `modules/loop-pipeline/tests/test_dot_render_compliance.py`,
  `test_topological_lint.py` (corpus sweeps updated to supply a placeholder `max_duration`
  param so the shipped `$`-token graphs still parse for lint-only purposes)

---

**Addendum (2026-08-31, feat/subscription-providers): the subscription-provider boundary.**
Two new providers -- `github-copilot` and `openai-chatgpt` (see entry 44) -- are servable
ONLY via a spawn worker (`coding-agent`/`amplifier-agent`), never via the `llm-direct`
worker this entry's rung-4 table serves. Both proxy MULTIPLE model families through one
mounted adapter, so `unified_llm.resolve_latest_for` (SDK adapters for the pure
`anthropic`/`openai`/`gemini` triad only) can never resolve a family-token/glob
`llm_model` (e.g. `sonnet`) for them -- there is no rung-4 row for either in
`_PROVIDER_DEFAULT_MODEL_PATTERN` and none is planned; adding one would require an
adapter this engine deliberately does not have. `_resolve_concrete_model` fails loud
BEFORE attempting a live resolve when the provider is one of these two
(`SUBSCRIPTION_ONLY_PROVIDERS`, `backend.py`), naming the real fix: an explicit CONCRETE
`llm_model` (passed straight through, no resolution), or none at all -- both mounted
provider MODULES document their own sensible `default_model`
(`github-copilot`: `"claude-opus-4.5"`; `openai-chatgpt`: `"latest"`, resolved
dynamically), so an absent `llm_model` is a supported, working configuration for either,
not a gap this entry's table needs to fill. See entry 44 for the full detection/mounting
story.

---

**Addendum (2026-09-02, fix/params-diagnostic-ledger-guard): the parse-site sweep, the
boundary decision, and the lesson.** Three things this entry left open, closed together.

**(a) The sweep: every parse site now receives `params`.** The "Implementation locations"
list above named `dot_parser.py`, `remote_dot.py`, and pipeline-runner's `runner.py` — the
DIRECT-RUN path. It was not the whole set. PR #42 swept three more, and the all-call-sites
guard added by this PR (below) found two beyond those. The full inventory, all threading
`params` as of this addendum:

| Call site | Path it serves | Closed by |
| --- | --- | --- |
| `modules/loop-pipeline/.../dot_parser.py` — `parse_dot()` | the mechanism itself | PR #32 (this entry) |
| `modules/loop-pipeline/.../remote_dot.py` — `load_remote_or_local_graph()` (2 calls: remote entry, local text) | direct run, remote or local | PR #32 (this entry) |
| `modules/pipeline-runner/.../runner.py` — `_load_graph()` / `drive_engine()` | CLI `run` / `resume` | PR #32 (this entry) |
| `modules/loop-pipeline/.../handlers/pipeline.py` | a `shape=folder` / `dot_file=` CHILD graph | PR #42 |
| `modules/loop-pipeline/.../handlers/manager_loop.py` | a manager-loop child dotfile | PR #42 |
| `modules/loop-pipeline/.../__init__.py` — mounted `PipelineOrchestrator` (which additionally read `config["params"]` only AFTER its parse) | the mounted orchestrator | PR #42 |
| `modules/loop-pipeline/.../remote_dot.py` — `extract_dot_file_refs()` | the MATERIALIZE-time tree walk | this PR |
| `modules/pipeline-runner/.../cli.py` — `cmd_lint()` | `dot-runner lint` | this PR |

The last two were both live faults, reproduced before being fixed. The remote tree walk
parses every fetched `.dot` IN FULL to find its `dot_file=` refs (deliberately the real
parser, not a regex), so a remote pipeline carrying `max_pipeline_duration="$max_duration"`
died during materialization — strictly before `load_remote_or_local_graph`'s own
params-aware parse of the entry could run — whatever the caller supplied. And `dot-runner
lint` never grew the `--param` flag `run` and `resume` have, so **the three pipelines this
entry shipped as its own first consumers could not be linted by this repo's own linter**;
the engine's corpus sweeps had quietly worked around the same wall by feeding `parse_dot` a
placeholder param directly (see this entry's Tests line), while the CLI had no such escape.
`lint` now accepts `--param`; because lint executes nothing, any placeholder that parses
suffices.

This PR also **rewords the missing-param diagnostic**. It previously said `Pass --param
<name>=<value>` — CLI vocabulary, fired on every path. It now names the mechanism per path:
`--param name=value` on the CLI, `config["params"]` when the orchestrator is mounted, or the
parent graph's own params when composed as a child. Where this entry's body above says the
`ValueError` names "the missing `--param`", read it as "names the missing param, and the
mechanism that supplies it on the path in use". The declarative-only contract is unchanged:
no shell-style default, no built-in fallback, still a loud pre-model-call failure.

**(b) The boundary decision (positive form): graph-level params CROSS the sub-pipeline
boundary, by design.** Stated affirmatively here so it is a decision on the record rather
than an accident of which sites happened to be swept, and deliberately in the shape of
entry 11's opposite-signed ruling for sessions. A child graph — a `shape=folder` /
`dot_file=` sub-pipeline (§9.4), or a manager-loop child dotfile (§4.11) — parses with **the
same param mapping its own nodes expand at execution time** (`context`'s
`graph.params_values`). This is symmetric with node-level `$param` expansion (entry 21),
which has *always* crossed the boundary: `PipelineHandler.execute` clones the whole parent
context, and the clone carries `graph.params_values` with it. Before the sweep, the
parse-time half stopped at the boundary while the execution-time half crossed it, making a
child graph the one place a `"$name"` graph attribute could never resolve — an asymmetry with
no decision behind it. Note the contrast with entry 11 is real and intended: an LLM *session*
does NOT cross this boundary (run-local, non-serializable, §5.3), while a param mapping does
(declarative, serializable, resolved before any model call). **Any future graph-level param
that must NOT cross this boundary requires its own ledger entry declaring so** — the default
is now "crosses", and a non-crossing param is the exception that must be written down.

**(c) The lesson: partial-coverage symmetry, again.** This is the same recurring class
`AGENTS.md` (S4) names, and the *second* time it has been paid for across these exact
sites. The `source_dir` fix walked the identical path: fixed on the standalone CLI path
first, then found still-broken on the mounted `PipelineOrchestrator` (the "second of the two
remaining sites" comment in `__init__.py`, and `test_orchestrator_source_dir.py`'s
docstring), then again on the agent-facing `run_pipeline` tool. A mechanism added on the
path its author was using is not shipped until every path that reaches the same code has it;
"threaded through the caller I tested" reads exactly like "threaded through" right up until
someone composes the graph. The structural response — rather than a fourth enumeration by
hand — is `modules/loop-pipeline/tests/test_graph_param_child_inheritance.py`'s AST guard,
which walks the package and asserts the invariant over the sites it *discovers*, so the next
new call site either threads `params` or fails by name. Its first run is the argument for
it: it found the `extract_dot_file_refs` site nobody had listed, which had survived both
PR #32 and PR #42 unnoticed.

---

## 44. Subscription-Provider Detection for Spawn Workers (`github-copilot` / `openai-chatgpt`)

**Classification: implementor-level extensibility, NOT a spec divergence.** Canonical
unified-llm spec §8.4 declares `llm_provider` an OPEN set ("openai, anthropic, gemini,
etc.") -- this entry is exactly that "etc.", exercised for the first time. No
`SPEC_CONFORMANCE.md` row is added: this is the SAME implementor extension point entry 40
(Worker Registry) already established for worker NAMES, applied here to provider NAMES.

**depends-on:** entry 36 (startup provider preflight), entry 40 (worker registry), entry 42
(per-provider default model, see that entry's 2026-08-31 addendum for the model-resolution
boundary this feature respects).

**Credit:** idea-transfer from external PR `microsoft/amplifier-bundle-attractor#322`
(treated as idea-transfer per maintainer ruling, not a literal merge) -- both the
sole-mounted provider default and the `prompt_profile` toolset-selection rung below are
ported from that PR's design.

**The scenario:** run pipelines on subscriptions users already have.
`llm_provider="github-copilot"` and `llm_provider="openai-chatgpt"` on box nodes now work
with the `coding-agent`/`amplifier-agent` spawn workers -- no Anthropic/OpenAI/Gemini API
key required. `llm-direct` (the bare unified-llm-spec loop) cannot serve either, by
architectural ruling (see below).

**★ The architectural constraint (non-negotiable).** `unified-llm-client` is the PURE
unified-llm-spec client -- SDK-direct `anthropic`/`openai`/`gemini`, and nothing else. Its
own `PROVIDER_ENV_KEYS`/`detect_configured_providers` (`unified_llm/client.py`) are NOT
touched by this feature and never grow a subscription-provider entry: teaching the pure
client providers it structurally cannot serve (no SDK adapter exists, or ever will, for a
GitHub-Copilot-proxied or ChatGPT-OAuth-proxied model family) would defeat the whole point
of "pure". Spawn workers proxy an arbitrary mounted PROVIDER MODULE instead, so a provider
whose auth is a subscription/OAuth flow (not an API key) is still perfectly servable there.

**The detection seam.** `modules/pipeline-runner/amplifier_module_pipeline_runner/
provider_detection.py` (new module) is the single registry (`PROVIDER_SPECS`) every
consumer now derives from -- refactored to ONE table rather than three independently
maintained collections (the preferred option this entry's own drift-class explicitly
calls for; see below):

- **Detection.** Native three delegate verbatim to `unified_llm.client.
  detect_configured_providers` (never re-declared -- issue #338's root cause). Two new
  probes:
  - `github-copilot` (env probe): configured iff `COPILOT_AGENT_TOKEN` or
    `COPILOT_GITHUB_TOKEN` is set (these carry inherent intent -- copilot-specific names),
    OR `GH_TOKEN`/`GITHUB_TOKEN` is set **and** the run explicitly asks for github-copilot
    (see INTENT RULE below). Mirrors `amplifier-module-provider-github-copilot`'s own
    `sdk_adapter` client token-resolution order (`COPILOT_AGENT_TOKEN` -> 
    `COPILOT_GITHUB_TOKEN` -> `GH_TOKEN` -> `GITHUB_TOKEN`, per that module's README).
  - `openai-chatgpt` (file probe): configured iff the OAuth token cache exists and is
    non-empty at `~/.amplifier/openai-chatgpt-oauth.json` (the exact path
    `amplifier-module-provider-openai-chatgpt`'s README documents, and its
    `token_file_path` config default) -- `.expanduser()`'d, overridable via
    `AMPLIFIER_OPENAI_CHATGPT_OAUTH_PATH_OVERRIDE` for hermetic tests.
- **★ INTENT RULE (github-copilot only).** `COPILOT_AGENT_TOKEN`/`COPILOT_GITHUB_TOKEN`
  are copilot-specific env var NAMES -- their mere presence already carries intent, so
  they always count. `GH_TOKEN`/`GITHUB_TOKEN` are GENERIC tokens (GitHub Actions injects
  `GITHUB_TOKEN` into every job; many developers already export `GH_TOKEN` for unrelated
  `gh` CLI use) -- presence alone carries no intent. They count ONLY when the run
  explicitly asks for github-copilot: some node in the DOT source declares
  `llm_provider="github-copilot"`. Auto-mounting (and, worse, attempting to authenticate)
  copilot into every ordinary CI lane just because `GITHUB_TOKEN` exists would be a
  surprise this rule exists to prevent. Detected via a conservative TEXT SCAN over the raw
  DOT source (`provider_detection.explicitly_requested_providers` -- a regex over
  `llm_provider=...` attribute assignments), not a full graph parse: worker/bundle
  resolution (`default_worker.resolve`, called from `cli.py`) runs BEFORE the graph is
  ever parsed into `Node` objects, so a real parse is not available yet at the point this
  signal is needed. `openai-chatgpt`'s file probe has no equivalent ambiguity -- the OAuth
  cache's mere existence already means a human deliberately ran the device-code login
  flow; there is no "generic, always-present" file it could be confused with.
- **Module-source map.** `default_worker._PROVIDER_MODULE_SOURCES` is now
  `provider_detection.module_source_map()` -- derived, never hand-maintained. New entries:
  `provider-github-copilot` (`git+https://github.com/microsoft/
  amplifier-module-provider-github-copilot@main`), `provider-openai-chatgpt`
  (`git+https://github.com/microsoft/amplifier-module-provider-openai-chatgpt@main`).
- **Profiles map.** `_synthesize_agent_bundle_yaml`'s `profiles:` routing map now iterates
  `provider_detection.PROVIDER_SPECS` (5 names) instead of `runner.PROVIDER_KEY_ENV` (the
  native-3 table, which stays exactly that -- the PURE `llm-direct`/CLI `--provider` table,
  deliberately never grown; see entry 42's addendum and the constraint above).
- **★ THE THREE-TABLE SYNC GUARD.** Detection table, module-source map, and profiles-map
  key set are this feature's own #338-shaped drift class -- three collections that must
  never silently disagree. Resolved by refactoring to the ONE table above rather than
  adding a fourth guard test to police three separate ones (the preferred option this
  entry's own review explicitly named): `test_provider_detection.py::
  test_three_tables_derive_from_one_registry` is the structural regression proof.

**llm-direct fail-loud.** A node declaring `llm_provider="github-copilot"`/
`"openai-chatgpt"` under `llm-direct` fails loud immediately
(`workers/direct_worker.py::DirectWorker.run`, `SUBSCRIPTION_ONLY_PROVIDERS` in
`backend.py`) naming the fix: *"`<provider>` is available via the coding-agent and
amplifier-agent workers -- add `--worker coding-agent` (or `--worker amplifier-agent`), or
set llm_provider to one of: anthropic, openai, gemini."* This fires BEFORE the generic
"no adapter found for provider" error a live `unified_llm.resolve_latest_for` call would
otherwise raise several calls deeper.

**Model selection.** Both providers proxy MULTIPLE model families through one mounted
adapter; `unified_llm.resolve_latest_for` has no adapter for either (pure native-3 only).
Decision: an explicit `llm_model` is NOT hard-required, because both provider MODULES
document a sensible `default_model` the module itself applies when config omits one
(`github-copilot`: `"claude-opus-4.5"`; `openai-chatgpt`: `"latest"`, resolved dynamically
to the current flagship, e.g. `gpt-5.6-sol`) -- letting the module default stand is a
supported, working configuration. A FAMILY-TOKEN/glob `llm_model` (e.g. `"sonnet"`) is a
different story: it can never be live-resolved for these two (`_resolve_concrete_model`
fails loud before attempting it, naming the fix -- an explicit concrete id, or omit
`llm_model` entirely). See entry 42's 2026-08-31 addendum for the full boundary note.

**Stolen from #322 (credited above).**

1. **Sole-mounted default.** `AmplifierBackend.run()`'s per-node provider resolution used
   to fall back to a LITERAL `"anthropic"` whenever a node declared no `llm_provider` at
   all -- wrong the instant a run mounts some other single provider (e.g. a
   subscription-only environment with just `github-copilot` configured). Fixed
   (`_implicit_default_provider`, `backend.py`): when exactly ONE provider is mounted
   (`profiles` -- the provider -> agent routing map -- has exactly one key), an implicit
   node now defaults to it. Zero or MULTIPLE mounted preserves the literal `"anthropic"`
   fallback byte-for-byte -- a deliberate, scope-bounded decision (verified today's
   behavior; the ambiguous multi-mount case is left unchanged rather than replaced with a
   fail-loud, to avoid regressing any existing multi-profile caller whose nodes omit
   `llm_provider` -- see `test_backend.py::test_backend_default_provider_is_anthropic`,
   unaffected).
2. **`prompt_profile` = toolset, not model family.** `loop-agent`'s `_resolve_base_prompt`
   picked `system-<provider>.md` by canonical provider (`anthropic`/`openai`/`gemini`
   only) -- an unrecognized provider (github-copilot/openai-chatgpt are NOT one of
   `KNOWN_PROVIDERS` by design; `openai-chatgpt` is additionally excluded from
   `canonical_provider`'s substring match via `_DISTINCT_COMPOUND_PROVIDERS`, the same
   mechanism `azure-openai` already uses, since it is a genuinely distinct,
   differently-configured provider) used to fail loud unconditionally. Two additions to
   `_resolve_base_prompt`'s precedence: (3) an explicit `prompt_profile` config key
   selects a toolset prompt directly (the system-*.md files are TOOLSET prompts -- which
   tool names/workflow the agent should use -- not model-FAMILY prompts), independent of
   which provider is mounted; (5) a KNOWN subscription provider defaults to the generic
   `"anthropic"` toolset prompt (its tool names -- `edit_file`/`write_file`/`read_file` --
   match the `tool-filesystem` module every synthesized bundle mounts; `openai`'s prompt
   assumes `apply_patch`, `gemini`'s assumes `read_many_files`, neither of which is
   mounted by default) rather than failing loud -- zero new config required. A genuinely
   unknown/typo'd provider name still fails loud exactly as before (scope guard: this is
   NOT a blanket "any unrecognized provider" policy -- see
   `test_system_prompt_wiring.py::test_unknown_provider_with_no_base_raises_loud_error`,
   unaffected, and this entry's own
   `test_unrecognized_provider_still_fails_loud_not_defaulted`).

**Implementation locations:**
- `modules/pipeline-runner/amplifier_module_pipeline_runner/provider_detection.py` (new) --
  `PROVIDER_SPECS`, `detect_configured_providers`, `explicitly_requested_providers`,
  `module_source_map`, `credential_hint`, `model_required_hint`
- `modules/pipeline-runner/amplifier_module_pipeline_runner/default_worker.py` --
  `_PROVIDER_MODULE_SOURCES`, `_detect_configured_providers`,
  `_synthesize_agent_bundle_yaml` (now `dot_source`-aware), `write_agent_bundle`, `resolve`
- `modules/pipeline-runner/amplifier_module_pipeline_runner/cli.py` -- threads `dot_source`
  into `default_worker.resolve(...)` from both `cmd_run`/`cmd_resume`
- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` --
  `SUBSCRIPTION_ONLY_PROVIDERS`, `_SUBSCRIPTION_MODEL_HINTS`,
  `_implicit_default_provider`, `_resolve_concrete_model` (subscription pre-check)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/direct_worker.py` --
  llm-direct fail-loud guard in `DirectWorker.run`
- `modules/loop-agent/amplifier_module_loop_agent/__init__.py` --
  `_SUBSCRIPTION_PROVIDER_DEFAULT_PROMPT_PROFILE`, `_resolve_base_prompt` (rungs 3 and 5)
- `modules/loop-agent/amplifier_module_loop_agent/agent_session.py` --
  `_DISTINCT_COMPOUND_PROVIDERS` gains `openai-chatgpt`/`openai_chatgpt`
- Tests: `modules/pipeline-runner/tests/test_provider_detection.py`,
  `test_synthesized_bundle_providers.py` (extended), `test_default_worker.py` (updated
  invariant), `modules/loop-pipeline/tests/test_subscription_provider_direct_worker.py`,
  `test_sole_mounted_provider_default.py`,
  `modules/loop-agent/tests/test_subscription_provider_prompt_profile.py`

---

## 45. Bounded Per-Call Context: Tool-Result Retention Window (coding-agent-loop §5/§8)

> **depends-on:** none
> **upstream action:** not applicable -- coding-agent-loop §8 designates this an extension
> point ("The following features are intentionally excluded from this core spec. They are
> valuable extensions that can be added on top of the architecture defined here"), and
> nothing here changes the attractor engine's own surface. No upstream filing is proposed.

**Classification: an extension in an area the coding-agent-loop spec explicitly designates
for extension, deliberately narrower than the feature §8 defers.** The contract in play is
`contracts/external/coding-agent-loop-spec-canonical.md`, not the attractor nlspec, so this
entry carries no `ledger/rows.yaml` row (that ledger answers to
`attractor-spec-canonical.md` and `contracts/engine-surface.v1.md`). `docs/
SPEC_CONFORMANCE_HISTORY.md`, the old home for `CAL-*` records, is frozen; per its own
successor note a new record belongs here.

### The measured problem

Read-only evidence, capsule-64-run2, worker session
`c2e6940c-4582-4569-9f51-d8d90ff44c48` (`events.jsonl`, 793 KB):

| | round 1 (`e1063bd1`) | round 2 (`c2e6940c`) |
|---|---|---|
| provider calls in ONE node visit | 92 | **164** |
| input tokens, first call | 17,000 | **24,334** |
| input tokens, median call | -- | **161,866** |
| input tokens, last call | 142,000 | **227,605** |
| wall clock | ~20 min | **~60 min** |

The node visit's cost is `Σ(input tokens)`, and that sum is quadratic in the number of
tool calls because the entire accumulated history is re-sent on every call. The 164-call
visit carried 166 tool results totalling 382,222 chars (~95K tokens) by the end.

**The finding that decides the design:** not one of those 166 results exceeded its per-tool
character limit. The largest was 17,112 chars against bash's 30,000 default (§5.2); the
median was ~2,300. Per-result truncation -- §5.1's MUST, which this repo implements in
`modules/hooks-tool-truncation` -- would not have moved that run at all. The leak is
ACCUMULATION, which §5.1 does not address and §5.5 explicitly hands to the host.

### What changed

**1. Conformance restoration (not an extension): §5.1's truncation is actually mounted.**
`modules/pipeline-runner/.../default_worker.py`'s `_HOOK_MODULE_SOURCES` gains
`hooks-tool-truncation`. The module has shipped in this repo, fully tested, since the spec
was vendored -- and, exactly like the Sec 26 session persister before issue #64, it was
never composed into the spawned named-worker session, so §5.1's MUST was unenforced on that
entire path. Mounted with NO `config:` block: the hook's own defaults ARE §5.2's per-tool
table, and overriding them here would be an engine author silently overruling a normative
table on every consumer's behalf.

**2. The extension: a tool-result retention window in loop-agent.**
`SessionConfig.tool_result_retention_turns` (default **20**, `0` disables). At request-build
time -- `messages.convert_history_to_messages`, reached through
`AgentSession._convert_history_to_messages`, the single seam every provider request is built
through -- tool results older than the window have their CONTENT replaced by:

```
[tool result elided: <tool> <n> chars; re-run to see]
```

Invariants, each pinned by a test in `modules/loop-agent/tests/test_context_bounding.py`:

- **Only `role="tool"` content is ever elided.** Assistant text, assistant reasoning, user
  turns and steering turns are always verbatim. The model's own record of what it decided
  is what makes an elided result recoverable; eliding it would make the loop forget its
  plan. (`test_assistant_text_is_never_elided`)
- **Elision replaces content, never the message.** Role, position and `tool_call_id` are
  preserved, so provider-side `tool_use`/`tool_result` pairing cannot break -- deleting old
  tool messages would make every request invalid the moment the window slid.
  (`test_elided_messages_keep_their_tool_call_id_and_position`)
- **The stub says what was removed and how to get it back**, mirroring §5.1's own marker
  contract. The full output is still in the event stream (`agent:tool_call_end` carries it
  untruncated, §4's "TOOL_CALL_END carries FULL untruncated output"), so the operator's copy
  is untouched and the model's recovery path is "re-run the tool".
- **`0` reproduces prior behavior byte-for-byte**, and that path is asserted permanently
  (`test_disabled_retention_reproduces_the_measured_leak`) so the plateau assertions can
  never become tautological.

Measured on the hermetic driver (40 rounds, 50,000-char tool result): with retention off,
late-window growth is 450,738 chars per 9 calls -- identical to early growth (450,711), the
24K→228K curve. With the window on, the same late growth is under 2% of it.

### Live measurement (same driver, same task, one knob)

`claude-haiku-4-5`, real `bash`/`read_file` tools, a real repository-audit task on this
repo, `hooks-tool-truncation` mounted with its shipped defaults in BOTH runs. The ONLY
difference is `tool_result_retention_turns`. Per-call input tokens:

| | retention=0 (main) | retention=20 (this branch) |
|---|---|---|
| provider calls | 39 | 34 |
| first call | 1,618 | 1,618 |
| median call | 53,215 | **38,578** |
| last call | 81,897 | **24,513** |
| peak call | 81,897 | **52,760** |
| slope, calls 5→33 | 1,646 tok/call | **331 tok/call** |
| Σ over the 34 common calls | 1,421,825 | **1,130,250 (−20.5%)** |

The two curves are byte-comparable for the first ~12 calls (1,618 / 2,056 / 7,005 / 10,995
… vs 1,618 / 2,062 / 7,017 / 11,005 …) -- the window is not full yet, so nothing is elided
and the runs are doing the same work. They separate at call ~13 and diverge from call ~22,
where the retention curve turns DOWNWARD (52,760 → 24,513) while the unbounded one keeps
climbing (54,807 → 81,897).

Honest limits on this measurement: two live LLM runs are not deterministic (39 vs 34 calls;
the model chose slightly different tool sequences), and this task's tool outputs are small
next to the capsule evidence above, which is why the saving here is 20.5% rather than the
order-of-magnitude the hermetic driver shows at 50,000-char results. The reduction scales
with how much tool output the visit accumulates, which is exactly the variable the measured
incident maxed out.

### Why this is §8's extension point and not §8's deferred feature

§5.5 says the agent "does NOT perform automatic compaction or summarization (that is out of
scope for this spec)" and §8 defers **"Compaction / Context Summarization. Automatic
conversation history summarization when approaching context limits ... a complex feature
with significant tradeoffs (information loss, summarization cost, pinned turns)."**

Every one of the three tradeoffs §8 names is the reason it defers summarization, and this
mechanism has none of them:

- **summarization cost** -- there is none. No model call, no second provider round trip.
  Elision is a pure string substitution at request-build time.
- **pinned turns** -- there is no pinning problem to solve, because the categories that
  would need pinning (system, user, assistant, steering) are never touched at all. The rule
  is categorical, not heuristic.
- **information loss** -- bounded, signposted and recoverable: the stub names the tool and
  the exact size, the full bytes remain in the event stream, and the model can re-run.
  §5.1 already establishes that lossy-with-a-marker is the spec's own accepted shape for
  keeping oversized content out of the window.

The honest counter-reading, stated plainly rather than argued away: §5.5's sentence is a
statement about observable agent behavior, and making retention default-ON changes that
behavior for every consumer of this module. A reader who takes that sentence as normative
would call this a divergence rather than an extension. That reading has an exact escape
hatch and it is one config key -- `tool_result_retention_turns: 0` restores §5.5's letter
byte-for-byte, which is why the disabled path is asserted permanently rather than left as
dead code. Default-ON is chosen because the measured alternative is a 60-minute node visit
whose last call carries 227,605 input tokens, and because §5.5's own stated purpose for the
80%-usage warning is to let "the host application ... implement its own context management
strategy" -- on this path, loop-agent's session IS that host, and the strategy is this one.

### Interaction with prompt caching (disclosed, not hidden)

A rolling window mutates the request prefix one message earlier on each successive call, so
a provider-side prompt cache keyed on the prefix will miss more often than it would against
an append-only history. This is a real cost and it is not measured here. It is accepted
because the two effects are not the same size: the window removes the bytes entirely
(bounded payload, bounded `Σ(input tokens)`), while caching only makes re-sending them
cheaper. A batched boundary (advance the elision point every K rounds instead of every
round, trading a slightly larger window for a prefix that is stable for K calls) is the
obvious refinement if caching evidence later says it is worth the extra knob; it is
deliberately NOT built now, on this repo's minimum-viable-change rule.

**Implementation locations:**
- `modules/loop-agent/amplifier_module_loop_agent/messages.py` --
  `TOOL_RESULT_ELIDED_MARKER`, `_elision_stub`, `convert_history_to_messages`'s
  `tool_result_retention_turns` keyword
- `modules/loop-agent/amplifier_module_loop_agent/config.py` --
  `SessionConfig.tool_result_retention_turns`
- `modules/loop-agent/amplifier_module_loop_agent/agent_session.py` --
  `AgentSession._convert_history_to_messages`
- `modules/pipeline-runner/amplifier_module_pipeline_runner/default_worker.py` --
  `_HOOK_MODULE_SOURCES` gains `hooks-tool-truncation`
- Tests: `modules/loop-agent/tests/test_context_bounding.py` (new),
  `modules/pipeline-runner/tests/test_synthesized_bundle_hooks.py` (extended)

---

## 46. Node-Declared Provider/Model/Effort Reach the Spawned Child (Silent-Substitution Repair)

> **depends-on:** Section 36 (provider preflight -- this closes the third mode of the same
> silent-substitution class Section 36 named two modes of), Section 40 (`worker=` selection --
> `llm_provider` picks the model family, `worker=` picks the mechanism; this entry makes the
> first half of that sentence true on the spawn path).
>
> **upstream action:** not applicable -- the canonical spec DEFINES the three attributes
> (Section 2.6 `:160-162`, Appendix A `:2018-2020`, Section 8.6's stylesheet grammar `:1460`
> all name exactly `llm_model` / `llm_provider` / `reasoning_effort`) and Section 4.5
> delegates backend internals to the implementer. Honoring a defined attribute is a
> conform-fix, not an extension; the refusal in change 2 is implementer-level configuration
> validation on a surface the spec is silent about. No spec change is needed and no
> conformant graph changes meaning.

**Classification: change 1 is a CONFORM-FIX (a spec-defined node attribute was not honored);
change 2 is an implementer-level fail-closed refusal on a spec-silent surface.**

### The measured problem

A node's declared provider/model/effort never reached the spawned child. Read-only evidence,
`node-matrix` run `20260907T043835Z` (`RESULTS.md`, `ca-gpt5-{low,medium,high}/`): three
variants declared `llm_provider="openai" llm_model="gpt-5" reasoning_effort=low|medium|high`
and **all three ran on Anthropic claude-sonnet-5**. Proof in the runs' own events: 139/139,
148/148, 159/159 responses carry `cache_creation_input_tokens`/`cache_read_input_tokens`
(keys only `provider-anthropic` emits), a least-squares fit of each row's `usage.cost_usd`
against its token counts returns $3.00/M in, $15.00/M out, $0.30/M cache-read -- sonnet
pricing -- and `reasoning_tokens` is 0 on every response in all four rows. The engine emitted
no warning of any kind; every row reported `status=success`.

The same defect is why `.github/capsule-pipeline/capsule.dot`'s `critique` node -- the ONE
judgment node, pinned `llm_provider="openai" llm_model="gpt-[5-9]*"` deliberately so the
judge does not share the maker's model family -- has been running on the maker's family
(anthropic) in every capsule run since the 0.2.0 worker-surface flip. The attribute names on
that node are the canonical ones and always were; nothing was misspelled. The claim in
`.github/workflows/capsule-specify.yml`'s preflight comment ("that attribute flows straight
through the named-worker path ... honored by coding-agent's adapter directly") and in
`.github/capsule-pipeline/README.md` delta 1 was true of the code's *intent* and false of its
behavior. `capsule.dot` is NOT edited by this entry: the pin was always correct; it simply
had no effect.

### Root cause -- a two-key seam, values delivered to the key nobody mounts

The engine's backend was never wrong. `AmplifierBackend._run_with_spawn` computes the node's
provider/model/effort and passes them as `orchestrator_config=` (plus
`provider_preferences=`) to the `session.spawn` capability, which forwards them to
`PreparedBundle.spawn`. That method merges `orchestrator_config` into a **top-level**
`mount_plan["orchestrator"]["config"]`. The orchestrator a spawned pipeline node actually
mounts is declared at `mount_plan["session"]["orchestrator"]` -- a different key, which that
merge never touches.

Measured at `5562a78`, one `--worker coding-agent` run of a node declaring
`llm_provider="openai" llm_model="gpt-5" reasoning_effort="medium"`, printed from inside
`PreparedBundle.spawn` and from inside `loop-agent`'s own provider selection:

```
PROBE-BACKEND   oc={'reasoning_effort': 'medium', 'llm_provider': 'openai'}
PROBE-PLAN2     top_orch     = {'config': {'reasoning_effort': 'medium',
                                           'llm_provider': 'openai'}}
                session_orch = {'module': 'loop-agent', 'config':
                                {worker, profiles, dot_source, logs_root,
                                 'llm_provider': 'anthropic'}}
PROBE-LOOPAGENT cfg_keys=['dot_source','llm_provider','logs_root','profiles','worker']
                llm_provider='anthropic'
```

Every per-node value the engine sends over that channel -- `llm_provider`,
`reasoning_effort`, `max_turns`, `user_instructions`, `thread_key` -- was therefore inert,
and the child ran on whatever the synthesized agent bundle declared: `default_worker.
_synthesize_agent_bundle_yaml`'s `llm_provider: anthropic`, a literal present since that
file's first commit (`58875e8`) and never revisited. Both spawn-capable workers read the
config from the same place, so BOTH `coding-agent` and `amplifier-agent` were affected
(`loop-agent/__init__.py:409`, `loop-amplifier-agent/__init__.py`'s `cfg.get("llm_provider")`).

Note what the failure was NOT: `loop-agent` has carried a fail-loud refusal for a
non-mounted declared provider since Bug B, and it never fired -- because the value it
examined was always the bundle's own `anthropic`, which IS mounted. A fail-loud guard on the
wrong value is silent by construction.

### What (two changes, one doctrine)

1. **Deliver the per-node config on the channel the child reads**
   (`pipeline-runner/runner.py`, `apply_orchestrator_config`, applied in `make_spawn_fn`'s
   `spawn_capability`). The overlay writes `orchestrator_config` onto the child bundle's own
   `session.orchestrator.config` before `prepared.spawn` composes it. Non-mutating: ONE
   resolved agent `Bundle` is cached per agent name and reused by every node, so an in-place
   write would leak one node's provider onto the next -- the same silent-substitution class,
   one layer down. Applied AFTER `child_constraint` so a caller-supplied constraint cannot
   drop it. Fail-loud when the agent bundle carries no inline `session.orchestrator` mapping,
   rather than spawning a child that would silently ignore its node.

   The upstream `orchestrator_config=` argument is still passed. It is inert today, costs
   nothing, and means both channels agree automatically if that seam is ever repaired
   upstream. This repair deliberately lives on this repo's own side of the seam: it needs no
   upstream release, and it is the runner that owns `session.spawn` here.

2. **Refuse a non-canonical provider-selection attribute at startup**
   (`loop-pipeline/preflight.py`, `check_provider_selection_attrs`, wired into BOTH engine
   entry points exactly as `check_provider_preflight` is). A node writing `provider="openai"`
   or `model="gpt-5"` reads to every human as a deliberate model choice and is read by
   nothing: the run takes the default provider and reports success. That is Section 36's Mode
   B silent substitution reached by a typo instead of by a missing profile, and it gets the
   same answer -- refuse before any node executes, naming the node, the attribute, and the
   canonical attribute to write instead.

   Deliberately a CURATED alias table (`PROVIDER_SELECTION_ALIASES`), not "any unknown
   attribute": the nlspec's node-attribute surface is open by design (Section 2.6 passes
   unrecognized attributes through, and Section 40's own `worker=` is an additive attribute),
   so refusing every unknown name would break conformant graphs. Only names that *look like*
   provider selection -- and could therefore be believed to work -- are policed. Scope
   mirrors `check_provider_preflight`: root graph, LLM node types only, static, no live call.
   Unlike the serviceability check it is NOT gated on `backend is None`: it makes no claim
   about what the run can serve, so it is equally true for an injected/mock backend.

### Behavior change (intended)

A graph that previously "worked" by silently running its declared provider on a different
provider now runs on the provider it declared -- and a run whose declared provider is
unserviceable fails loud at Section 36's preflight instead of quietly succeeding on the
default. Two consequences worth stating plainly rather than discovering later: a
dual-family-critique pipeline that has actually been single-family becomes genuinely
dual-family (and now requires the second family's credential to start), and cost/latency for
any such node moves to the declared model's real economics.

### Evidence

Live, same micro-graph, same command, before and after (`--worker coding-agent`, node
declaring `openai`/`gpt-5`/`medium`), reading each run's own `provider:response` usage:

| | before | after |
|---|---|---|
| `cache_creation_input_tokens` | present on every response (anthropic-only key) | absent |
| `reasoning_tokens` | `null` | `1024`, then `576` |
| served family | anthropic | openai |

**Implementation locations:**

- `modules/pipeline-runner/amplifier_module_pipeline_runner/runner.py` --
  `apply_orchestrator_config` + its application in `make_spawn_fn`
- `modules/loop-pipeline/amplifier_module_loop_pipeline/preflight.py` --
  `PROVIDER_SELECTION_ALIASES`, `check_provider_selection_attrs`
- `modules/loop-pipeline/amplifier_module_loop_pipeline/__init__.py` -- orchestrator wiring
  (step 5a)
- `modules/pipeline-runner/amplifier_module_pipeline_runner/runner.py` -- `drive_engine` wiring
- `modules/pipeline-runner/amplifier_module_pipeline_runner/compat.py` -- new required-symbol
  entry so a stale engine names itself instead of raising a bare `ImportError`
- Tests (both RED-proofed):
  `modules/pipeline-runner/tests/test_node_provider_honored_on_spawn.py`,
  `modules/loop-pipeline/tests/test_provider_selection_attrs_preflight.py`

## 47. `max_agent_turns`: a Spec-Silent Per-Node Turn Cap, and What Its Unit Actually Is

> **depends-on:** Section 40 (`worker=` selection -- this attribute is honored on BOTH
> worker paths, and means a different thing on each), Section 46 (node-declared values
> reaching the spawned child -- the delivery channel this cap rides).
>
> **upstream action:** not applicable -- the canonical spec never names `max_agent_turns`
> (grep of `contracts/external/attractor-spec-canonical.md`: zero hits), and Section 4.5
> delegates backend internals to the implementer, so a per-node turn cap is an implementer
> surface the spec is silent about rather than a gap in it. Nothing here changes the
> engine's own behavior; this entry is a decision RECORD for a surface the engine already
> implements and nothing documented.

**Classification: implementer extension on a spec-silent surface. No `ledger/rows.yaml` row
-- that ledger binds to clauses in `attractor-spec-canonical.md`, and there is no clause
here to bind to.** Dated 2026-09-07.

### Why this entry exists now

`max_agent_turns` has been a real, working, tested node attribute on both worker paths since
before the worker registry split, and it was used by **no graph in this repository**. The
capsule pipeline review (`docs/designs/REVIEW-pipelines-2026-09.md` Sec3.4 item 4) found it
by reading `backend.py`, proposed the first two uses of it, and asked whether its numbers
were right (that review's Q3). Answering Q3 required measuring, and the measurement produced
a fact about the attribute that nothing in the repo stated: **its unit is not a provider
call.**

### What the attribute does, per path

| worker | where it lands | what bounds |
|---|---|---|
| spawn (`coding-agent`, `amplifier-agent`) | `orchestrator_config["max_turns"]` (`backend.py:402-404` -> `:700`), overlaid onto the child bundle's own `session.orchestrator.config` (Sec 46) | `loop-agent`'s session-wide turn wall: `self._history.turn_count >= self._config.max_turns` (`agent_session.py:560-563`) |
| `llm-direct` | `generate(max_tool_rounds=...)` (`workers/direct_worker.py:206-218`) | `unified_llm`'s tool-loop rounds, replacing the `_MAX_TOOL_LOOP_ROUNDS = 20` default (`backend.py:84`) |

Absent, the spawn path is **unbounded** (`SessionConfig.max_turns` defaults to `0` =
unlimited, `config.py:31`) and the direct path is bounded at 20.

### The measured unit: ~2 turns per provider call

`SessionHistory.turn_count` is `len(self._turns)` (`turns.py:88`), and the loop appends a
`UserTurn` once, an `AssistantTurn` per provider call (`agent_session.py:702`), **and a
`ToolResultsTurn` per tool round** (`:743`). A node that calls tools on nearly every turn
therefore spends about two turns per provider call.

Measured exactly, not estimated. The capsule review proposed `author max_agent_turns=110`
believing that bought ~110 provider calls. Run on this branch against the `node-matrix`
`ca-anthropic-default` workload (the capsule `author` node on issue #64, engine = this
branch, `provider-anthropic` `d7355b6`):

| | measured |
|---|---|
| provider calls before the wall | **55** |
| tool calls | 56 |
| turns at the wall | `1 UserTurn + 55 AssistantTurns + 54 ToolResultsTurns` = **110, exactly** |
| wall clock | 24.8 min |
| what the node produced | **nothing** -- `dot-runner: status=fail`, `must_write= contract: the artifact at '.../.ai/capsule/DEFINITION.verify.sh' does not exist` |

### The consequence that decides how caps are chosen

**A turn cap is a wall, not a truncation.** When it trips, `loop-agent` ends the session and
the node then fails its `must_write=` contract with no artifact at all. A cap set below a
visit that has already been observed to converge does not produce a smaller capsule -- it
produces no capsule, and (in `capsule.dot`) routes the round to `triage`.

So a cap must sit above the largest CONVERGING visit measured for that node, in the
attribute's own units, with headroom. The two caps this repo now ships:

| node | largest converging visit | evidence | 1.25x headroom | cap shipped |
|---|---|---|---|---|
| `author` | 164 provider calls | Actions `34064448082`, session `c2e6940c`, status success | 205 calls | `2 x 205` = **410** |
| `critique` | 125 provider calls | `capsule-64-run3`, session `9b7537d2`, status success, 39.9 min | `ceil(156.25)` = 157 calls | `2 x 157` = **314** |

Both review-proposed numbers (110, 90) were below their node's own measured converging visit
and are not shipped. `.github/capsule-pipeline/test_turn_caps.py` pins the floors so a later
"tighten the budget" edit fails in CI rather than in a 5-hour capsule run.

### Related finding: `llm-direct` has NO tools on the CLI / Actions path

Recorded here because it is the reason the same review's change 3 (moving `postmortem` and
`diagnose` onto `worker="llm-direct"` for a *bounded* budget) is **not** applied, and because
the bound above is the only part of that proposal that survives.

`drive_engine` constructs `AmplifierBackend(...)` with no `tools=` argument, so
`self._tools` is `{}` (`backend.py:190`), `_build_unified_tools({})` is `[]`, and
`DirectWorker.run` sends `"tools": tools or None` -- i.e. `None`. Measured live on this
branch: a one-node graph declaring `worker="llm-direct" llm_provider="anthropic"`, run
through the real CLI, instructed to `read_file` a file or else answer `NO TOOLS AVAILABLE`,
answered `NO TOOLS AVAILABLE.` and wrote nothing. `postmortem`'s own measured shape is 18
`read_file` + 2 `write_file` calls, and both nodes declare `must_write=`; the move would
convert a working salvage path into a guaranteed artifact-contract failure.

**Implementation locations:**

- `modules/loop-pipeline/amplifier_module_loop_pipeline/backend.py` -- `:402-404` (read +
  int-convert), `:700` (`orchestrator_config["max_turns"]`)
- `modules/loop-pipeline/amplifier_module_loop_pipeline/workers/direct_worker.py` --
  `:206-218` (`max_tool_rounds`)
- `modules/loop-agent/amplifier_module_loop_agent/agent_session.py:560-563` -- the wall
- `.github/capsule-pipeline/capsule.dot` -- `author`, `critique` (the first two uses)
- Tests (all RED-proofed):
  `modules/loop-pipeline/tests/test_attribute_passthrough.py` (both paths, pre-existing),
  `modules/pipeline-runner/tests/test_node_provider_honored_on_spawn.py` (the join onto the
  child bundle), `modules/pipeline-runner/tests/test_engine_native_direct_provider.py` (the
  empty tool set), `.github/capsule-pipeline/test_turn_caps.py` (the shipped floors)

*Addendum (2026-09-08, owner ruling): the three shipped graphs now declare
`llm_provider="luna"`, no `llm_model`, `reasoning_effort="high"`, and
`max_agent_turns` on every box/prompt (LLM-consuming) node. `luna` is the
configured provider instance established by Section 36; omitting `llm_model`
deliberately keeps its default model in one settings entry. `high` is the
effort measured for the successful k=3 author choice in PR #84; no node has
evidence for a lower effort.*

*The cap formula is `2 * ceil(1.25 * largest provider-call count)`: Section
47's measured two-turn unit first, then the 25% headroom. Read-only event
evidence supplied the maxima: orient 155 (`34162618376`), rival 451
(`34162618376`), feature author 575 (`34162618376`), mutate 37
(`capsule-64-run3`), mutate_b 58 (`capsule-64-run3`), void 78
(`34161733454`), critique 125 (`capsule-64-run3`), and postmortem 39
(`capsule-64-run3`). Thus the derived caps are 388, 1128, 1438, 94, 146,
196, 314, and 98 respectively. The already-proven `capsule.dot` author
cap remains 410 (164 calls, Actions `34064448082`) by the owner instruction
to keep it.*

*No durable per-node event history exists for task-runner's attempt,
diagnose, feedback, package, or second critic. Their caps are explicit
Anthropic-run assumptions rather than invented observations: attempt/package
use the conservative 575-call author proxy; diagnose/postmortem use the
39-call tool-writing failure-analysis proxy; feedback uses the 58-call
alternate-maker proxy; critique_b uses the 125-call independent-critic
proxy. `.github/capsule-pipeline/test_turn_caps.py` contains the complete
graph/node census, exact caps, sources, and these assumptions, so a new
LLM node cannot escape the pin or cap silently.*

## 49. Author-selected Unbounded Goal Traversal and Interrupted Children

**Classification:** implementer extension on graph attributes (Attractor
canonical §3.2), with honest child-completion handling at §4.5. No frozen
contract or ledger assertion changes. Owner instruction dated 2026-10-09:
Goals must not have arbitrary turn, attempt or traversal budgets.

An explicit graph `max_steps=0` removes the engine's traversal safety ceiling
for both root and subgraph execution. Omitted values preserve the existing
node-count ceiling for other graphs; positive values remain explicit bounds,
and negative values are rejected. Explicit zero also removes the engine's
50-hop gate/failure-routing retry ceiling; per-node infrastructure retry policy
is unchanged. Graph composition alone cannot remove the
engine-imposed ceiling, which is why an author-controlled attribute is needed.
Cancellation and externally owned deadlines are unchanged; this does not
authorize additional capacity or privilege.

Coding-agent canonical §2.5 distinguishes completed execution from interrupted
execution. A spawned child's `incomplete` or `cancelled` envelope is a failed,
unfinished execution, regardless of intermediate prose or success JSON. Its
status file cannot override that lifecycle fact. Completed children retain the
existing §41 external status-file channel and verdict parsing.

Evidence: `test_goal_unbounded_execution.py` exercises root/subgraph convergence
beyond the old ceiling and interrupted text/status-file refusal.

## 48. CI-Safe Escalation Artifacts Must Be Actionable

**Classification: implementer extension on a spec-silent surface. No
`ledger/rows.yaml` row applies.** Dated 2026-09-08; owner ruling recorded in
issue #78's authenticated criteria.

**What:** An `escalate` human gate with no configured `Interviewer` writes
`.ai/escalation.md` and ends loudly instead of selecting an arbitrary outgoing
edge. Interactive gates keep the canonical choice-and-route behavior.

For a partial-met finding without a proposal, the artifact names each remaining
non-guard `AC-<n>` and requires a scoped proposal with a RED proof and ordinary
CI; it does not manufacture an approve/reject decision. A proposal-backed
artifact names the proposal URL and states that the maintainer is deciding
whether its scoped diff is the right response to the recorded finding.

**Why:** A CI run cannot honestly choose a human option. More importantly, a
maintainer cannot approve a proposal that does not exist. The feature graph
therefore continues when only ordinary feature criteria remain UNMET and every
guard is MET, preserving the already-MET rows as base invariants while its
capsule proves the remaining work.

**Evidence:** `modules/loop-pipeline/tests/test_human.py` asserts both
no-proposal and proposal-backed artifacts, while the existing interactive
human-gate tests remain the removed-path control. The `redgate` partial-census
probe in the feature pipeline returns `red_ok` when AC-1 remains UNMET and
AC-3/AC-4 guards plus AC-5 are already MET.

*Addendum (2026-09-08, post-merge proof of issue #78): CI now refuses a bare
`escalate` payload instead of serializing the generic prompt and first option
as an owner decision. A valid CI escalation must carry either a proposal URL
or all of `escalation.question`, `escalation.evidence`, and
`escalation.next_action`; evidence must name an `AC-<n>` or conflicting
evidence, and the graph must offer materially different options. The refusal
is the distinct terminal `refused_escalation` finding and its workflows render
the repair action rather than an approve/abandon prompt. This remains an
implementer extension on the spec-silent CI artifact surface, so no frozen
contract or ledger row changes. `outcome_classifier.py` also gives a
checkpoint-proven `write_green_finding` precedence over a stray
`.ai/escalation.md`: Actions run `34201009463` actually followed
`redgate -> write_green_finding -> done` with an all-MET census; the capsule
gate's synthetic no-Interviewer probe left the generic artifact behind, and
the old existence-only classifier misreported that test residue as an
escalation.*

## 49. Nested Tool Results Stay Machine-Readable Until Model Delivery

**Classification: additive host integration on a spec-silent surface.** Dated
2026-10-23. The pinned `coding-agent-loop-spec-canonical.md` §5.1 requires
truncation before output is sent to the LLM, with full output in the event
stream; §§5.2–5.3 define limits and character-before-line order. Those rules
remain unchanged for ordinary calls and the outer programmatic tool's selected
output. The spec does not define the host's `tools.dispatch` nested-call API.

An attributed nested call returns structured data to its active caller, which
selects the output to send to the model. Applying textual head/tail truncation
to that intermediate `ToolResult` destroyed its success/error fields and made
completed mutations appear unknown. The truncation hook now leaves matching
host-attributed child events intact. It does not skip other hooks, grant tool
authority, infer success from pre-hook data, or change the caller's bounded
result/transport/output limits. Incomplete or mismatched attribution still
takes ordinary truncation. Full child evidence remains in ordinary events.

This is implemented at the optional hook boundary, not in the graph engine;
no `.dot` behavior or frozen conformance row changes. The real Core/live
dispatcher, JavaScript tool worker and hook regression proves two saved effects
occur once, failed and denied calls remain distinct, cancellation remains
unknown without rollback, and both selected-output and nested-result limits
retain confirmed outcomes. The ordinary-call control still truncates with the
required warning and retains full event output. Evidence owner:
`modules/hooks-tool-truncation/tests/test_nested_dispatch.py`.
