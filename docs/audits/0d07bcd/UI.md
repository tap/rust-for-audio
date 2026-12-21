# RFC-0001 · Frontend and system architecture review

**Verdict — revise.** The plan allows a well-formed but unauthorized command and a delayed control aimed at the wrong live graph to escape the proposed checks. Define the acceptance tests before relying on F07 or designing the editor around the proposed boundaries.

## Review record

The following fields apply to every finding. Each heading supplies its ID and severity.

- Reviewed commit: `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`, tap/rust-for-audio PR #1.
- Reviewer/lens: independent Codex review, lens 6, frontend/system architect.
- Date: 2026-12-21 UTC.
- Status: open.
- Owner: unassigned.
- Disposition / rationale: pending owner decision.
- Resolution PR / commit: none.
- Independent re-review evidence: none yet.
- Assumptions reviewed: R4 requires Tauri and recursive semantics. P3, ADRs 0004–0005 and the illustrative grammar remain provisional. A trusted local author can open untrusted data. The reference path and the Volume III capstone must work before Volume IV. An edited revision may differ from what is audible. Hardware budgets and supported targets remain open.
- Limitations: static review of all 18 tracked files. The omissions are observed in the plan. Scenarios below are hypothetical counterexamples to its acceptance criteria. No claim about an installed Tauri version, actual Catenae behavior, exploitability, device performance or implemented defect. No external sources used. The RFC contains no build, book, runtime, CI, locked dependencies or target matrix. V01–V17 were reviewed as proposals only. No executable checks, packaging, assistive technology sessions, device runs or F01–F08 spikes performed ([`docs/PR_BODY.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PR_BODY.md#L11), [`docs/VERIFICATION.md:37-53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L37-L53)).
- Closure scope: revise the RFC to assign each specified test, expected result and evidence to a gate. Implementation results belong to the indicated later milestone. Owner disposition and independent re-review remain outstanding.

<a id="aud-ui-01"></a>

## AUD-UI-01 · High · IPC validation leaves caller authority unspecified

- Requirement/lesson IDs: R4, R8 · III.01–02, III.07–08, III.29–30 · F07, V15.
- File and section: [`docs/ARCHITECTURE.md:32-46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L32-L46), [`62-64`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L62-L64) (runtime and threat model), [`docs/CURRICULUM.md:75-82`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L75-L82), [`103-106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L103-L106) (workbench and gate), [`docs/FEASIBILITY.md:13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L13) (F07), [`docs/VERIFICATION.md:27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L27) (V15).
- Claim / concern: The RFC treats IPC as untrusted but identifies no host-side rules for who can invoke a command or what resources that command may touch. F07 asks for “IPC rejection” without specifying a denied operation.
- Evidence and reproduction (hypothesis): Reject a malformed frequency and pass a schema-valid request to start recording from a caller without recording permission. A range check and the stated negative test can both pass. A valid export request can likewise name a destination outside the user's selected scope.
- Impact: A session or recording action could run without the intended user's authority. The review would have no criterion to distinguish payload validation from access control.
- Proposed resolution: Add a caller × command × resource table to ADR 0005. Define trusted windows and navigation, default denial elsewhere, minimal plugin permissions, host enforcement of resource selection and bounded parsing before work. Check the chosen mechanism against pinned documentation. Introduce the boundary with the first command.
- Measurable closure criterion: F07 specifies one permitted call, the same valid call from a denied context, and malformed input from the permitted caller. V15 at M5 adds recording and out-of-scope file cases using test doubles. All denials must yield zero file/device operations, jobs and graph mutations. Record effective packaged permissions and results by target.

<a id="aud-ui-02"></a>

## AUD-UI-02 · High · Revision checks stop at publication

- Requirement/lesson IDs: R4, R5 · II.10, III.02–03, III.16, III.19–20, III.22, IV.26–28 · F05, F07, V10, V15.
- File and section: [`docs/ARCHITECTURE.md:28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L28), [`46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L46), [`58-60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) (controls and live changes), [`docs/CURRICULUM.md:76-77`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L76-L77), [`90-96`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L90-L96), [`106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L106) (controls, editing and gate), [`docs/FEASIBILITY.md:11-13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L11-L13) (revision checks).
- Claim / concern: Stale compiler results are covered. The plan leaves the target of runtime parameter events and the handling of late acknowledgements unspecified when edited and audible revisions diverge.
- Evidence and reproduction (hypothesis): Delay a gain update for graph A, slot 0. Replace that stage in draft B with another gain at slot 0. While B fails validation, move its slider. Then repair and publish B and deliver A's delayed update. Both values are valid at either slot. Neither wrong-target write requires a stale kernel publication.
- Impact: Editing a rejected draft could change live sound. After a successful swap an old update could operate a different stage while the inspector displays the expected value.
- Proposed resolution: Give the host authority over draft, accepted and audible revisions. Specify whether controls address the draft or the live graph. Bind live events to a generation, stable node and parameter, resolve to bounded handles off-thread, and reject outdated targets at consumption. Scope coalescing and replies to that identity. Include undo and session reload.
- Measurable closure criterion: M5 V10/V15 requires a deterministic reference-backend trace with failed edit, successful swap, delayed events in both directions, undo and reordered replies. Assert unchanged live output on invalid edits, zero writes to other targets, correct audible revision and a successful current-generation update. Repeat the trace at M6 with delayed compilation.

<a id="aud-ui-03"></a>

## AUD-UI-03 · High · Round trips can erase hierarchy or exchange node identities

- Requirement/lesson IDs: R4–R6 · III.08–19, III.27, IV.02–06, IV.29 · ADR 0004, V15.
- File and section: [`docs/ARCHITECTURE.md:12-28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L12-L28) (source of truth), [`docs/CURRICULUM.md:82-94`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L82-L94), [`106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L106), [`115-119`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L115-L119) (editing, grammar and equality), [`docs/ROADMAP.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L11) (M5).
- Claim / concern: “Round-trip” lacks an equality rule for each representation. The provisional binary chain grammar admits two parses of three stages. It gives no identity encoding. The plan prohibits unjustified flattening but leaves edit legality and identity recovery undefined.
- Evidence and reproduction (hypothesis): Take three stages with either left or right grouping. A flat printer can emit the same token sequence for both. A parser with one association cannot recover both. Separately, exchange two identical stateful siblings with distinct IDs. Printed expressions can compare equal while probes or state follow the wrong sibling. A single representative round trip misses both cases.
- Impact: A presentation change, text import or undo can silently change hierarchy, routing or state ownership. Reference and compiler frontends can interpret the same saved project differently.
- Proposed resolution: Define the supported subset and grouping rule before III.17, pending F01. Specify session equality including IDs, ordered branches, parameters and schema, and DSL equality over expressible semantics. Encode grouping or reject unsupported shapes. Give ambiguous imports fresh identities and explicit reset unless mapping is proven. Define structural edits as atomic operations on parent slots. Keep incomplete gestures outside accepted plans.
- Measurable closure criterion: ADR 0004 and M5 require fixtures for both groupings, repeated siblings, branch reorder, duplicate IDs, illegal reparenting into a descendant, undo and layout-only movement. Verify exact session identity, documented text equality or rejection, no semantic revision for layout, and no accepted-plan change on invalid moves. Reuse these fixtures in IV.04.

<a id="aud-ui-04"></a>

## AUD-UI-04 · Medium · A stalled renderer can escape both timing tests

- Requirement/lesson IDs: R2, R4 · II.11, III.04–07, III.24, III.30 · F06–07, V12, V15.
- File and section: [`docs/ARCHITECTURE.md:40-46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L40-L46) (snapshots and devices), [`docs/FEASIBILITY.md:12-13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L12-L13) (F06–07), [`docs/VERIFICATION.md:24-27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L24-L27) (RT and GUI), [`docs/ROADMAP.md:48`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L48) (frontend risk).
- Claim / concern: The callback queue is bounded, but no test follows a snapshot through IPC to a slow consumer, especially across a device restart. Callback load and plot responsiveness can be measured independently.
- Evidence and reproduction (hypothesis): Pause rendering for 30 seconds while a worker drains a bounded audio queue and submits 30 snapshots per second without waiting. Up to 900 submissions could await display. Reopen at a different sample rate before resuming. Old FFT bins can appear on a new frequency axis even if the callback never blocks.
- Impact: Memory, display latency and control delays can grow while the two proposed measurements look acceptable. Stale telemetry can mislead a measurement exercise.
- Proposed resolution: Bound outstanding UI work end to end, for example by pulling the latest snapshot. Carry stream generation, rate, sequence and acquisition time. Specify cancellation, stale-data indication and resubscription. Keep transport errors independent of lossy plot updates.
- Measurable closure criterion: F07 defines a stall/restart trace with a simulated producer. M5 repeats under representative audio load. Record maximum pending count/bytes, age at recovery, control delay and underruns against declared target budgets. Require zero previous-stream samples displayed under the new rate and bounded pending work when stall duration doubles.

<a id="aud-ui-05"></a>

## AUD-UI-05 · Medium · Keyboard coverage ends before nested editing

- Requirement/lesson IDs: R2, R4 · III.10–16, III.19, III.22, III.24–25 · V15.
- File and section: [`docs/CURRICULUM.md:84-99`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L84-L99), [`106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L106) (workbench tasks), [`docs/PEDAGOGY.md:26-28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L26-L28) (accessibility), [`docs/VERIFICATION.md:27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L27) (GUI), [`docs/ROADMAP.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L11) (M5).
- Claim / concern: III.11 introduces keyboard editing before hierarchy, joint diagnostics and generated controls. V15 names accessibility without a task demonstrating those features together.
- Evidence and reproduction (hypothesis): A user can tab to a top-level stage and move it. After expanding parallel branches containing identical labels, a highlighted invalid joint has no announced branch path. Undo removes the focused element. A flat keyboard smoke test still succeeds.
- Impact: A learner who cannot use dragging, color or audio feedback may have no way to locate and repair a nested error or verify the resulting signal.
- Proposed resolution: Require a navigable semantic outline or equivalent accessible controls, branch and port names with units, keyboard alternatives to drag, deterministic focus recovery, textual diagnostics and numerical plot summaries.
- Measurable closure criterion: M5 V15 records a keyboard-only and screen-reader walkthrough on a declared target. Enter a nested branch, connect incompatible ports, identify both ports and reason, repair, undo, recover focus and read one measurement with units. Require completion without pointer, color cues or playback and verify the same AST as the pointer path.

<a id="aud-ui-06"></a>

## AUD-UI-06 · Medium · No dependency check protects the standalone editor

- Requirement/lesson IDs: R4–R6 · II.18–20, III.17–18, III.27–30, IV.02–07, IV.17 · M4–M6.
- File and section: [`docs/ARCHITECTURE.md:7-10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L7-L10), [`48-54`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L48-L54) (evolution and fallback), [`docs/PEDAGOGY.md:28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L28) (independent capstones), [`docs/ROADMAP.md:10-12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L10-L12), [`27-30`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L27-L30) (layout and gates), [`docs/VERIFICATION.md:14-16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L14-L16), [`35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L35), [`49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L49) (build matrix).
- Claim / concern: The proposed crate list and supported feature sets leave dependency direction unspecified. A successful full workspace build cannot establish that the reference workbench starts without the compiler.
- Evidence and reproduction (hypothesis): Place the shared expression parser inside the JIT crate and import it from the workbench. A machine provisioned for IV can pass every full build and select the interpreter at runtime. A reader with only III prerequisites could fail during linking, before fallback is reachable.
- Impact: Adding IV could invalidate the promised independent III workflow or duplicate the grammar to keep it buildable.
- Proposed resolution: Assign one compiler-independent semantic layer responsibility for parsing, validation, registry contracts and diagnostics. Keep Tauri as an adapter and native compilation optional. Specify which dependencies each volume's documented baseline requires, including any permitted local Catenae prerequisite.
- Measurable closure criterion: M5 and M6 specify a clean build and launch of the reference editor without Clang/LLVM JIT libraries, followed by opening, editing and rendering a nested session. Independently test the same model fixtures headlessly without the GUI. Record pinned commands and dependency evidence for both configurations, plus the full M6 configuration.

## Reproduction record

Exact read-only review commands from the shared workspace, in Bash. All returned success. Git 2.56.1, GNU Bash 5.2.37(1)-release x86_64-pc-linux-gnu, GNU coreutils 9.7. HEAD matched the recorded SHA, both status checks were empty, and the inventory contained 18 files totaling 610 lines. The final diff check covered working-tree changes against HEAD only. The targeted search supplemented the complete read.

```bash
cd /workspace/scratch/rust-for-audio && git rev-parse HEAD && git status --short && git ls-files && wc -l $(git ls-files) && cat AGENTS.md && cat docs/audits/PROTOCOL.md
cd /workspace/scratch/rust-for-audio && for f in AGENTS.md README.md docs/{ARCHITECTURE,CHARTER,CODEX_BOOTSTRAP,CURRICULUM}.md; do echo "$f"; nl -ba "$f"; done
cd /workspace/scratch/rust-for-audio && for f in docs/{FEASIBILITY,IMPORT,PEDAGOGY,PR_BODY,ROADMAP,STYLE_GUIDE,VERIFICATION}.md docs/audits/*.md docs/decisions/*.md; do echo "$f"; nl -ba "$f"; done
cd /workspace/scratch/rust-for-audio && git --version && bash --version && nl --version && cat --version && wc --version && date -u && git diff --check HEAD && git status --short && test -d /workspace/scratch/reports-0d07bcd
cd /workspace/scratch/rust-for-audio && git grep -nEi 'capabilit|origin|permission|authoriz|accessib|keyboard|telemetry|stale|revisio(ned|ns)|revok|undo|redo|round.trip|session|device' -- docs/{ARCHITECTURE,CURRICULUM,FEASIBILITY,VERIFICATION}.md
```
