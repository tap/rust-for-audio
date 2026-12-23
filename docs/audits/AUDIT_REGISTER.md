# RFC-0001 audit register

## Four-volume draft

2026-12-23 UTC · [PR #54 repairs and independent re-review](experiments/pr54/README.md)
maps all 26 findings to their evidence. The offline draft awaits owner
review. Distribution remains on hold under SEC-05. No risk acceptance,
license decision or merge is recorded here.

## Volume I teaching draft

2026-12-22 UTC · The [I.21–26 review](experiments/volume1.md) records
two low-severity findings closed on independent recheck. The draft
now reaches the offline synthesizer. Owner review, risk decisions and
the tagged release checks remain open.

## M2 human trial update

**2026-12-21 UTC · through [`439f0a9`](https://github.com/tap/rust-for-audio/commit/439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c).** The owner reported successful human trials on macOS and on Windows using the Windows Subsystem for Linux (WSL). Both outcomes are reported in aggregate. No participant data, task-level scores or assumptions about assistance are included.

The [pilot materials](../../pilot/README.md) are unchanged from [`cfcab5c`](https://github.com/tap/rust-for-audio/tree/cfcab5ce33ec5d7414dbd109f5861ed5888ba2b9/pilot). The report does not establish which commands each reader ran, whether the later [setup companion](../PILOT_SETUP.md) was used, or native Windows compatibility. Use the [M2 criteria](../PEDAGOGY.md#pilot-evaluation) for the separate pacing decision. The continuous I.01–18 replay belongs to M3.

The owner approved merging PRs #16–21. See the independent follow-up reviews for the [register](followup/register.md), [handoff](followup/handoff.md), [timing evidence](followup/performance.md), [pilot setup](followup/pilot.md), [editor](followup/editor.md) and [compiler](followup/compiler.md). Licensing is deferred. Live admission, generated native execution and release permissions remain open.

## Open decisions after PR 15

**2026-12-21 UTC · through [`22b6826`](https://github.com/tap/rust-for-audio/commit/22b68269947badedc4172296d6c81e80f58a5612).** [#4](https://github.com/tap/rust-for-audio/pull/4) brought the RFC and audits from #1–3 to main. The owner approved merging #10–15. [#10](https://github.com/tap/rust-for-audio/pull/10) integrated #8 and #9. The merges establish which revisions landed. Individual risk decisions, [ADR approvals](../decisions/README.md), milestone acceptance and permission to release require their own records.

### Priorities before expanding scope

1. **Keep unsafe or unqualified paths closed.** F06 failed its synthetic timing screen. Keep processing offline, F02 owners on their creating thread and generated native execution disabled. Apply the F04 target policy before any generated call. F05 and F06 must cover each actual live backend, including the reference engine.
2. **Keep licensing deferred.** Follow the [F01 permissions by operation](../../tests/f01/README.md#rights-by-operation). Keep restricted inputs, outputs and logs local. No new rights for hosted native checks, export or distribution follow from the reviews.
3. **Review learner evidence.** The [M2 update](#m2-human-trial-update) supersedes the pending outcome recorded at this revision. Before scaling to M3, obtain a pacing decision and [owner decisions on each failed or untested M0a dependency](../ROADMAP.md#dependencies-and-scope).

### Evidence and next checks

These are the results at the reviewed revisions. Use the linked reports to distinguish inspection from execution. Apply the full [experiment criteria](../FEASIBILITY.md) and each finding’s original closure test to the proposed scope.

| Scope | Reviewed evidence and corrections | Evidence still needed |
|---|---|---|
| M1 · [F08 #5](../../tools/README.md) | Single gain project, HTML/PDF, diagnostics and local release rehearsal. [#7 re-review](f08-f01/review-2/README.md) and [replay](f08-f01/review-2/REPLAY.md) through `8723792`. | Inspect both rendered pages visually. An invisible plot can retain its dimensions. Verify [required jobs](../VERIFICATION.md#required-ci-result) on the candidate and authenticate a separate trusted rebuild with [V16–17 clearance](../VERIFICATION.md#release-trust-and-permissions) before release. |
| M2 · [Pilot #9](../../pilot/FACILITATOR.md) | [Rust RL1–RL4](../../pilot/pilot-lang.md) and [DSP](../../pilot/pilot-audio.md) rechecked at `f12cd67`, [newcomer](../../pilot/pilot-new.md) through `cf9ffb7`. Desk reviews and automated replay cover three snapshots. | Use a private [trial sheet](../../pilot/TRIAL.md) per reader without personal details. Require unaided passes on A, B1, B2a–c and C. Revise and retest assisted, blocked or incorrect steps before [pacing review](../PEDAGOGY.md#pilot-evaluation). Continuous I.01–18 replay remains due at M3. |
| [F01 #6](../../tests/f01/README.md) | Local C++ subset at Catenae `d985230`. [#7 re-review](f08-f01/review-2/README.md) at `5fd1a39` covers chunk identity, dry tags and header isolation. | Require a pinned mapping, independent trace and permissions for each additional form and combination. Keep fixed blocks model-only and native export disabled. |
| [F02 #8](../../tests/f02/README.md) | Offline gain and delay. [Rust](../../tests/f02/bridge-rust.md) and [native](../../tests/f02/bridge-native.md) inspections through `f5ef0dc` cover encapsulation and reset failure. Reset retains workspace without guaranteeing cleared scratch. | Complete V09 dynamic safety checks where supported. Before transfer, trace the actual owner through F05 cancellation, retirement and shutdown with exactly one destruction on an allowed thread. |
| [F04 #12](../../tests/f04/README.md) | Synthetic denials and an installed Python reference only. [F04-01 through F04-04](f04/REVIEW.md) rechecked at `3a90642`. | Review real target inputs, ABI and imports. Observe write exclusion during execution and prove denied executable memory prevents invocation. Repeat F03 from the installed package and check provenance and rights. |
| [F03 #11](../../tests/f03/README.md) | Fixed C++ to LLVM IR and ORC definition only. [F03-01](f03/REVIEW.md) at `670d05c` calls for manual fingerprint comparison. | Bound inputs and compiler work. After F04 target review, [force two Catenae specializations](../VERIFICATION.md#backend-identity-and-recovery) through lookup and invocation. Reject missing, stale and substitute entries. Compare against direct native and independent traces. |
| [F05 #13](../../tests/f05/README.md) | Sequential model. [AUD-RT05-01 and AUD-RT05-02](f05/REVIEW.md) rechecked at `f457c5b` for exhaustion and fade history. | Independently review V09–10 ordering and stress concurrent owners through shutdown without another callback. Prove bounded retirement and state destruction before code removal. Withhold unloading until proven safe. |
| [F06 #14](../../tests/f06/README.md) | **Rejected.** Three of 20,000 calls exceeded the 1,333,333 ns period. Maximum 2,825,173 ns. [AUD-RT06-01 and AUD-RT06-02](f06/REVIEW.md) fixes at `02e6332` cover ramps and report retention. No timing rerun in #14. | Reassess workload and scheduling. Run fresh [V11–12 device trials](../VERIFICATION.md#live-qualification) with declared budgets, completed transitions, allocation and free counters, stall load and recovery checks. |
| [F07 #15](../../tests/f07/README.md) | Browser fixture and [mock Tauri schema command](../../tests/f07/desktop/README.md). [AUD-F07-UI-01 through AUD-F07-UI-06](f07/REVIEW.md) rechecked through `2787b14`. | Verify packaged caller denials with zero side effects, resource bounds, assistive technology and real stalls under audio load. Repeat [delayed probe identity](../VERIFICATION.md#editor-evidence) at M5 and M6. Run the separate M5 frontend learner trial. |

### Record a disposition

- **Planning.** Start from the [51 original findings](#finding-log) and [AUD-UI-07](#revision-review). The nine revised-plan reviews address requirements. Keep the execution checks at their named gates.
- **Experiments.** The [21 F08/F01 findings](f08-f01/README.md#finding-register) from [#7](https://github.com/tap/rust-for-audio/pull/7) and the later reviews above have separate scopes. Keep the reviewers' original IDs and ratings. For observations without an ID, cite the report, revision and section. The historical verdicts and checklist below refer to the candidates at review time.
- **Owner decision.** Follow the [protocol](PROTOCOL.md#disposition-workflow). Items without a recorded owner remain unassigned. For each open item record the [finding](FINDING_TEMPLATE.md), owner or unassigned, scope, dated rationale, resolution PR and commit, evidence and independent re-review. Resolve high findings or record explicit owner acceptance with mitigation. Record any medium or low deferral against a milestone. Unresolved safety or licensing blockers still prevent the affected claim or distribution.

## First implementation reviews

**Revisions ready for owner review.** See the [second review](f08-f01/review-2/README.md) for the tested revisions, follow-up controls and remaining limitations. The [F08 and F01 review register](f08-f01/README.md) records the independent verdicts, counterexamples and proposed closure checks for [PR #5](https://github.com/tap/rust-for-audio/pull/5) and [PR #6](https://github.com/tap/rust-for-audio/pull/6). These findings concern the two experiments. The earlier plan reviews below retain their original scope and status at review time.

## Foundation review history

**Ready for owner review.** Nine independent AI reviewers checked the [revised plan in PR #3](https://github.com/tap/rust-for-audio/pull/3) on 2026-12-21 UTC. All nine found the original acceptance criteria addressed at the planning stage. The [reports](#independent-reports) distinguish that judgment from the execution evidence due later. Owner disposition remains open for the 51 original findings and one new finding.

## Revision review

The second round covers [`195356c`](https://github.com/tap/rust-for-audio/commit/195356c3a63d35ab6d1902e328839ef91ba9b6e6) against the [first audit in PR #2](https://github.com/tap/rust-for-audio/pull/2). Three reviewers then checked the affected criteria again at [`db54021`](https://github.com/tap/rust-for-audio/commit/db5402190791b1ea21156ed132539d69740de87a). Their addenda record the outcomes.

| Follow-up | Revision and remaining evidence | Independent assessment |
|---|---|---|
| AUD-UI-07 · New · Medium · Open · Unassigned | [Probe identity](../ARCHITECTURE.md#controls-and-telemetry) now includes generation, node and port. At M5 and M6 the [delayed telemetry test](../VERIFICATION.md#editor-evidence) must detect a reading from A attributed to B even at the same sample rate. | [Frontend](195356c/UI.md) |
| AUD-CPP-04 · Tracking clarification | The register and [offline replay](../PEDAGOGY.md#independent-release-replay) now require a wrong learner edit to fail at M1/F08, M2 and each volume entry. | [C++ newcomer](195356c/CPP.md) |
| AUD-CAT-02 · Test clarification | [F02](../FEASIBILITY.md#f02--native-bridge) requires separate peer reset and destruction trials against isolated controls. | [Catenae](195356c/CAT.md) |

## Original audit

**First review — revise before baseline approval.** All nine reviewers recommended revision. They recorded 51 open findings across 22 related decisions. The counts include overlapping findings from different lenses. There are 23 high, 27 medium and 1 low severity findings. No reviewer classified a finding as a blocker.

Reviewed on 2026-12-21 UTC against [PR #1](https://github.com/tap/rust-for-audio/pull/1) at [`0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`](https://github.com/tap/rust-for-audio/commit/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9), based on `0c8fcaf8a1cf728a06443dc10960ec3fd2240503`. The owner decides dispositions under the [audit protocol](PROTOCOL.md).

## Proposed disposition of the original findings

Revise the plan for all 51 findings. The [finding log](#finding-log) links each ID to its original evidence and each proposed gate to the revised acceptance rule. The gate names when the team must demonstrate the rule. The original verdicts below describe the first review. All findings remain open for owner adjudication.

Use the [roadmap](../ROADMAP.md#dependencies-and-scope) for sequencing. At M0 review the changed requirements. At the named gate require the linked test and the original closure criteria, record actual results and re-review gaps. Retiring the one-time import procedure requires only document review. Implementation and hardware evidence are still due at their respective gates.

## Priorities from the first review

The immediate changes concern what the RFC requires for a pass. The planned experiments can supply the evidence later, once authorized. The following order is the coordinator’s recommendation. Each reviewer’s severity and full closure criteria remain in the linked reports.

1. **Give the pilot a fair test.** M2 jumps from program anatomy to buffer moves and then from borrowing to traits. A reader could fail because they have never seen a vector or a method receiver. Supply the missing preparation and record what a reader can do without coaching. [Newcomer](0d07bcd/CPP.md#aud-cpp-01) · [Editor](0d07bcd/EDIT.md#aud-edit-01)
2. **Define what counts as verified and releasable.** A green job that selects required tests can hide a skipped native run. A local build can also contain material excluded from public packages. Require results tied to the current commit, trusted release inputs and an artifact inventory for each permission state. [Verification](0d07bcd/VER.md#aud-ver-01) · [Security](0d07bcd/SEC.md#aud-sec-02)
3. **Connect native integration to live use.** Single-threaded bridge tests and a toy handoff can both pass when the real handle must stay on its creating thread. Specify who can process and destroy each handle. Require a bound on callback work and a tested retirement path from the first live editor swap in III.20. [Rust](0d07bcd/RUST.md#aud-rust-01) · [DSP](0d07bcd/DSP.md#aud-dsp-01) · [Compiler](0d07bcd/JIT.md#aud-jit-03)
4. **Identify what actually ran.** Correct samples could come from the interpreter or an older graph. Force a lookup failure and require the JIT verification case to fail. In a separate playback recovery case, check which graph stays audible, where late controls go and what the editor reports. [Compiler](0d07bcd/JIT.md#aud-jit-01) · [Verification](0d07bcd/VER.md#aud-ver-02) · [Frontend](0d07bcd/UI.md#aud-ui-02)

## Decisions shared across reviews

Each finding appears once in this table. Grouping preserves differences in scope and severity. For example, the Catenae reviewer rates ambiguous grouping medium. The frontend reviewer rates the broader risk of losing hierarchy and swapping stateful identities high. Resolving grouping alone would leave identity open.

| Decision | Proposed acceptance rule | Review findings |
|---|---|---|
| **Pilot entry** | Give each selected pilot lesson a runnable starting point and name the concepts it must introduce or supply. Test the path with a new Rust reader. | [CPP-01](0d07bcd/CPP.md#aud-cpp-01), [CPP-02](0d07bcd/CPP.md#aud-cpp-02), [RUST-03](0d07bcd/RUST.md#aud-rust-03), [EDIT-01](0d07bcd/EDIT.md#aud-edit-01) |
| **Move semantics** | Distinguish the C++ cast from the operation it selects. Check Rust copying, moves, reinitialization and partial moves separately. | [RUST-02](0d07bcd/RUST.md#aud-rust-02), [CPP-03](0d07bcd/CPP.md#aud-cpp-03) |
| **Learner evidence** | Test the prompt, a plausible wrong answer and the learner’s own target. Anchor the intended diagnostic to the teaching site and require a passing repair. | [CPP-04](0d07bcd/CPP.md#aud-cpp-04), [RUST-05](0d07bcd/RUST.md#aud-rust-05), [EDIT-03](0d07bcd/EDIT.md#aud-edit-03), [VER-04](0d07bcd/VER.md#aud-ver-04) |
| **Build independence** | Prove each promised configuration on a clean target. Include the embedded consumer, native linkage and the Volume III editor with only its prerequisites. | [RUST-04](0d07bcd/RUST.md#aud-rust-04), [CPP-05](0d07bcd/CPP.md#aud-cpp-05), [UI-06](0d07bcd/UI.md#aud-ui-06), [EDIT-02](0d07bcd/EDIT.md#aud-edit-02) |
| **Later prerequisites** | Make the parser and kernel harness available before the labs that use them. Test the web prerequisites with a newcomer. Keep optional lowering out of the required path. | [CPP-06](0d07bcd/CPP.md#aud-cpp-06), [JIT-07](0d07bcd/JIT.md#aud-jit-07), [EDIT-05](0d07bcd/EDIT.md#aud-edit-05) |
| **Release scope** | Specify what readers, CI and distributors can obtain, build and verify for each Catenae permission state. | [CAT-04](0d07bcd/CAT.md#aud-cat-04), [SEC-02](0d07bcd/SEC.md#aud-sec-02) |
| **Native semantics** | Require distinguishing native fixtures per supported operator, including channel routing, block history and mixed-rate timing. Derive expected traces independently of shared routing code. | [CAT-01](0d07bcd/CAT.md#aud-cat-01), [DSP-04](0d07bcd/DSP.md#aud-dsp-04), [VER-05](0d07bcd/VER.md#aud-ver-05) |
| **Foreign ownership** | Trace two independent handles through preparation, audio use and destruction on permitted threads. Exercise interference and shutdown cases. | [CAT-02](0d07bcd/CAT.md#aud-cat-02), [RUST-01](0d07bcd/RUST.md#aud-rust-01), [SEC-03](0d07bcd/SEC.md#aud-sec-03) |
| **Graph identity** | Define which groupings and node identities survive text and session round trips. Test reordered identical siblings. | [CAT-03](0d07bcd/CAT.md#aud-cat-03), [UI-03](0d07bcd/UI.md#aud-ui-03) |
| **Live revisions** | Specify audible output, control targets and diagnostics for cold start, failed edits and late replies. Admit each live backend against its own timing evidence. | [DSP-03](0d07bcd/DSP.md#aud-dsp-03), [JIT-06](0d07bcd/JIT.md#aud-jit-06), [UI-02](0d07bcd/UI.md#aud-ui-02) |
| **Bounded work** | Limit events serviced per callback and pending UI snapshots. Test continuous refill and stalled consumers over a declared window that includes completed transitions. | [DSP-01](0d07bcd/DSP.md#aud-dsp-01), [UI-04](0d07bcd/UI.md#aud-ui-04), [VER-06](0d07bcd/VER.md#aud-ver-06) |
| **State lifecycle** | Keep probe history out of playback. Require safe migration or reset, then destroy dependent state before unloading its code. Bound retained memory if unloading is deferred. | [DSP-02](0d07bcd/DSP.md#aud-dsp-02), [JIT-03](0d07bcd/JIT.md#aud-jit-03), [SEC-06](0d07bcd/SEC.md#aud-sec-06) |
| **Compiler identity** | Demonstrate the exact generated entry ran. Fail a forced JIT test when a dependency is missing. Recheck target and ABI compatibility on cache hits. | [JIT-01](0d07bcd/JIT.md#aud-jit-01), [JIT-02](0d07bcd/JIT.md#aud-jit-02), [JIT-04](0d07bcd/JIT.md#aud-jit-04), [VER-02](0d07bcd/VER.md#aud-ver-02) |
| **Floating point** | Name the rounding, contraction and nonfinite rules. Include a witness where tolerant comparison accepts a forbidden change. | [DSP-05](0d07bcd/DSP.md#aud-dsp-05), [JIT-05](0d07bcd/JIT.md#aud-jit-05) |
| **Caller authority** | Test a well-formed request from an unauthorized caller and verify zero side effects. | [UI-01](0d07bcd/UI.md#aud-ui-01) |
| **Accessible editing** | Walk through a nested editing error, repair and undo from the keyboard with focus and an accessible explanation. | [UI-05](0d07bcd/UI.md#aud-ui-05) |
| **Lesson evidence** | Choose a failure case that teaches the intended skill, including accessibility and timing failures where relevant. | [EDIT-04](0d07bcd/EDIT.md#aud-edit-04) |
| **Public CI** | Require actual results for the current revision. Build release artifacts from trusted inputs and reject substitutions from PR jobs. | [VER-01](0d07bcd/VER.md#aud-ver-01), [SEC-01](0d07bcd/SEC.md#aud-sec-01) |
| **Publication** | Tie each listing to its expected example and test. Reject a swapped anchor or stale PDF. | [VER-03](0d07bcd/VER.md#aud-ver-03) |
| **Resource limits** | Enforce budgets before decoding or compiling expensive graphs. Bound total expanded processing cost, including nested rate changes. | [SEC-04](0d07bcd/SEC.md#aud-sec-04) |
| **Executable memory** | Test code memory protections, allowed symbols and denial of executable memory before the first native execution claim. | [SEC-05](0d07bcd/SEC.md#aud-sec-05) |
| **Import procedure** | Retire the empty-repository instructions or check the archive against a trusted manifest before copying files. | [SEC-07](0d07bcd/SEC.md#aud-sec-07) |

## Independent reports

Each report includes assumptions, commands, checks, counterexamples, limits and proposed closure criteria. Source links refer to the reviewed commit. Each round used nine fresh contexts with the [common prompt and assigned lens](PROTOCOL.md). Reviewers read all 18 tracked files in the first round and all 27 in the second. Severity counts below describe the first round. These are independent AI reviews of a documentation draft. The C++ newcomer review simulates a learner walkthrough. At that review, a human pilot, upstream source audit, feasibility experiments and implementation tests were pending.

| First report | First verdict | High | Medium | Low | Revision review |
|---|---|---:|---:|---:|---|
| [Rust](0d07bcd/RUST.md) | Revise | 1 | 4 | 0 | [Ready for owner review](195356c/RUST.md) |
| [C++ newcomer](0d07bcd/CPP.md) | Revise | 1 | 5 | 0 | [Ready for owner review](195356c/CPP.md) |
| [DSP and real-time audio](0d07bcd/DSP.md) | Revise | 3 | 2 | 0 | [Ready for owner review](195356c/DSP.md) |
| [Catenae](0d07bcd/CAT.md) | Revise | 2 | 2 | 0 | [Ready for owner review](195356c/CAT.md) |
| [Compiler](0d07bcd/JIT.md) | Revise | 4 | 3 | 0 | [Ready for owner review](195356c/JIT.md) |
| [Frontend and systems](0d07bcd/UI.md) | Revise | 3 | 3 | 0 | [Ready for owner review](195356c/UI.md) |
| [Technical editing](0d07bcd/EDIT.md) | Revise | 2 | 3 | 0 | [Ready for owner review](195356c/EDIT.md) |
| [Verification](0d07bcd/VER.md) | Revise | 2 | 4 | 0 | [Ready for owner review](195356c/VER.md) |
| [Security and supply chain](0d07bcd/SEC.md) | Revise | 5 | 1 | 1 | [Ready for owner review](195356c/SEC.md) |

## Finding log

Every ID links to its evidence, proposed fix and closure test. All dispositions await the owner. Record rationale, affected scope, the resolution PR or commit and independent re-review evidence before closing a finding. High findings require resolution or explicit owner acceptance with rationale and mitigation. Open safety and licensing blockers prevent the affected claims or distribution.

| ID | Lens | Severity | Finding / location | Status | Owner | Proposed gate |
|---|---|---|---|---|---|---|
| [AUD-RUST-01](0d07bcd/RUST.md#aud-rust-01) | Rust | High | Prove thread transfer of the actual foreign owner | Open | Unassigned | [F02 / F05](../ARCHITECTURE.md#foreign-ownership) |
| [AUD-CPP-01](0d07bcd/CPP.md#aud-cpp-01) | C++ newcomer | High | Pilot assumes lessons scheduled after the pilot | Open | Unassigned | [M2](../PEDAGOGY.md#pilot-evaluation) |
| [AUD-DSP-01](0d07bcd/DSP.md#aud-dsp-01) | DSP and real-time audio | High | Queue capacity does not bound work per callback | Open | Unassigned | [F06 / M5–6](../FEASIBILITY.md#f06--real-time-admission) |
| [AUD-DSP-02](0d07bcd/DSP.md#aud-dsp-02) | DSP and real-time audio | High | Offline kernel exercise can leak probe history into playback | Open | Unassigned | [F05 / M5–6](../FEASIBILITY.md#f05--publication-and-retirement) |
| [AUD-DSP-03](0d07bcd/DSP.md#aud-dsp-03) | DSP and real-time audio | High | A reference backend has no live admission rule | Open | Unassigned | [F06 / M5–6](../ARCHITECTURE.md#failure-and-fallback) |
| [AUD-CAT-01](0d07bcd/CAT.md#aud-cat-01) | Catenae | High | A serial smoke test can pass without verifying the recursive operators | Open | Unassigned | [F01](../FEASIBILITY.md#f01--native-semantics-and-permissions) |
| [AUD-CAT-02](0d07bcd/CAT.md#aud-cat-02) | Catenae | High | F02 misses cross-handle state and workspace isolation | Open | Unassigned | [F02](../FEASIBILITY.md#f02--native-bridge) |
| [AUD-JIT-01](0d07bcd/JIT.md#aud-jit-01) | Compiler | High | Prove which compiler and kernel ran | Open | Unassigned | [F03](../FEASIBILITY.md#f03--actual-in-memory-compilation) |
| [AUD-JIT-02](0d07bcd/JIT.md#aud-jit-02) | Compiler | High | Link and initialize every reachable dependency before publication | Open | Unassigned | [F03 / M6](../VERIFICATION.md#backend-identity-and-recovery) |
| [AUD-JIT-03](0d07bcd/JIT.md#aud-jit-03) | Compiler | High | State can outlive the code needed to destroy it | Open | Unassigned | [F05 / M6](../ARCHITECTURE.md#publication-and-retirement) |
| [AUD-JIT-04](0d07bcd/JIT.md#aud-jit-04) | Compiler | High | Cache hits need the same target and ABI checks as fresh code | Open | Unassigned | [F03 / M6](../VERIFICATION.md#backend-identity-and-recovery) |
| [AUD-UI-01](0d07bcd/UI.md#aud-ui-01) | Frontend and systems | High | IPC validation leaves caller authority unspecified | Open | Unassigned | [F07](../ARCHITECTURE.md#authority-and-limits) |
| [AUD-UI-02](0d07bcd/UI.md#aud-ui-02) | Frontend and systems | High | Revision checks stop at publication | Open | Unassigned | [M5–6](../ARCHITECTURE.md#controls-and-telemetry) |
| [AUD-UI-03](0d07bcd/UI.md#aud-ui-03) | Frontend and systems | High | Round trips can erase hierarchy or exchange node identities | Open | Unassigned | [M5](../ARCHITECTURE.md#model-and-identity) |
| [AUD-EDIT-01](0d07bcd/EDIT.md#aud-edit-01) | Technical editing | High | Pilot assumes the prerequisite teaching it needs to evaluate | Open | Unassigned | [M2](../PEDAGOGY.md#pilot-evaluation) |
| [AUD-EDIT-02](0d07bcd/EDIT.md#aud-edit-02) | Technical editing | High | Later volumes lack an independent release test | Open | Unassigned | [M3–6](../PEDAGOGY.md#independent-release-replay) |
| [AUD-VER-01](0d07bcd/VER.md#aud-ver-01) | Verification | High | A required check can finish before required jobs | Open | Unassigned | [M1](../VERIFICATION.md#required-ci-result) |
| [AUD-VER-02](0d07bcd/VER.md#aud-ver-02) | Verification | High | Fallback can masquerade as JIT execution | Open | Unassigned | [F03 / M6](../VERIFICATION.md#backend-identity-and-recovery) |
| [AUD-SEC-01](0d07bcd/SEC.md#aud-sec-01) | Security and supply chain | High | Release jobs lack a trust boundary for PR outputs | Open | Unassigned | [M1](../VERIFICATION.md#release-trust-and-permissions) |
| [AUD-SEC-02](0d07bcd/SEC.md#aud-sec-02) | Security and supply chain | High | Local-only Catenae use lacks a release exclusion test | Open | Unassigned | [F01 / F04](../VERIFICATION.md#release-trust-and-permissions) |
| [AUD-SEC-03](0d07bcd/SEC.md#aud-sec-03) | Security and supply chain | High | The FFI handoff needs an explicit ownership and failure contract | Open | Unassigned | [F02](../FEASIBILITY.md#f02--native-bridge) |
| [AUD-SEC-04](0d07bcd/SEC.md#aud-sec-04) | Security and supply chain | High | Graph limits do not specify when to bound expanded work | Open | Unassigned | [F03 / F07](../FEASIBILITY.md#input-limits-for-f03-and-f07) |
| [AUD-SEC-05](0d07bcd/SEC.md#aud-sec-05) | Security and supply chain | High | Native execution policy is checked too late | Open | Unassigned | [F03–04](../FEASIBILITY.md#f04--target-and-package) |
| [AUD-RUST-02](0d07bcd/RUST.md#aud-rust-02) | Rust | Medium | Narrow the C++ and Rust move comparison | Open | Unassigned | [M2–3](../PEDAGOGY.md#ownership-predictions) |
| [AUD-RUST-03](0d07bcd/RUST.md#aud-rust-03) | Rust | Medium | Reconcile iterator Item with the prescribed trait sequence | Open | Unassigned | [M2–3](../CURRICULUM.md#first-use-map) |
| [AUD-RUST-04](0d07bcd/RUST.md#aud-rust-04) | Rust | Medium | Verify the embedded feature set independently | Open | Unassigned | [M4](../VERIFICATION.md#independent-builds) |
| [AUD-RUST-05](0d07bcd/RUST.md#aud-rust-05) | Rust | Medium | Bind expected errors to the teaching site | Open | Unassigned | [F08](../VERIFICATION.md#source-to-book) |
| [AUD-CPP-02](0d07bcd/CPP.md#aud-cpp-02) | C++ newcomer | Medium | Early labs depend on unnamed Rust features | Open | Unassigned | [M2–3](../CURRICULUM.md#first-use-map) |
| [AUD-CPP-03](0d07bcd/CPP.md#aud-cpp-03) | C++ newcomer | Medium | The move analogy predicts the wrong operations | Open | Unassigned | [M2–3](../PEDAGOGY.md#ownership-predictions) |
| [AUD-CPP-04](0d07bcd/CPP.md#aud-cpp-04) | C++ newcomer | Medium | A workspace test can pass without the learner's edit | Open | Unassigned | [M1/F08, M2 and M3–6](../PEDAGOGY.md#independent-release-replay) |
| [AUD-CPP-05](0d07bcd/CPP.md#aud-cpp-05) | C++ newcomer | Medium | The first mixed-language build lacks a taught route | Open | Unassigned | [M4](../CURRICULUM.md#native-build-and-ownership) |
| [AUD-CPP-06](0d07bcd/CPP.md#aud-cpp-06) | C++ newcomer | Medium | Editor and compiler exercises borrow later instruction | Open | Unassigned | [M5–6](../CURRICULUM.md#editor-entry) |
| [AUD-DSP-04](0d07bcd/DSP.md#aud-dsp-04) | DSP and real-time audio | Medium | Latency and events lack a shared frame clock | Open | Unassigned | [F01–03](../VERIFICATION.md#numerical-evidence) |
| [AUD-DSP-05](0d07bcd/DSP.md#aud-dsp-05) | DSP and real-time audio | Medium | A tolerance pass cannot establish strict arithmetic | Open | Unassigned | [F03 / M6](../ARCHITECTURE.md#arithmetic-modes) |
| [AUD-CAT-03](0d07bcd/CAT.md#aud-cat-03) | Catenae | Medium | The proposed text syntax loses chain grouping | Open | Unassigned | [M5](../ARCHITECTURE.md#model-and-identity) |
| [AUD-CAT-04](0d07bcd/CAT.md#aud-cat-04) | Catenae | Medium | Local-only scope leaves the supported build and release path ambiguous | Open | Unassigned | [F01](../FEASIBILITY.md#f01--native-semantics-and-permissions) |
| [AUD-JIT-05](0d07bcd/JIT.md#aud-jit-05) | Compiler | Medium | Give strict optimization a falsifiable numerical contract | Open | Unassigned | [F03 / M6](../ARCHITECTURE.md#arithmetic-modes) |
| [AUD-JIT-06](0d07bcd/JIT.md#aud-jit-06) | Compiler | Medium | Make compilation failure outcomes observable | Open | Unassigned | [F06 / M5–6](../ARCHITECTURE.md#failure-and-fallback) |
| [AUD-JIT-07](0d07bcd/JIT.md#aud-jit-07) | Compiler | Medium | Clarify the first executable compiler labs | Open | Unassigned | [M6](../CURRICULUM.md#compiler-entry) |
| [AUD-UI-04](0d07bcd/UI.md#aud-ui-04) | Frontend and systems | Medium | A stalled renderer can escape both timing tests | Open | Unassigned | [F07 / M5](../FEASIBILITY.md#f07--structural-editor) |
| [AUD-UI-05](0d07bcd/UI.md#aud-ui-05) | Frontend and systems | Medium | Keyboard coverage ends before nested editing | Open | Unassigned | [M5](../VERIFICATION.md#editor-evidence) |
| [AUD-UI-06](0d07bcd/UI.md#aud-ui-06) | Frontend and systems | Medium | No dependency check protects the standalone editor | Open | Unassigned | [M5–6](../VERIFICATION.md#independent-builds) |
| [AUD-EDIT-03](0d07bcd/EDIT.md#aud-edit-03) | Technical editing | Medium | A tested solution can leave the exercise untested | Open | Unassigned | [M2](../PEDAGOGY.md#exercise-evidence) |
| [AUD-EDIT-04](0d07bcd/EDIT.md#aud-edit-04) | Technical editing | Medium | Uniform lesson requirements invite irrelevant failure demonstrations | Open | Unassigned | [M2](../PEDAGOGY.md#lesson-sequence) |
| [AUD-EDIT-05](0d07bcd/EDIT.md#aud-edit-05) | Technical editing | Medium | The frontend learning risk has no matching pilot | Open | Unassigned | [M5](../PEDAGOGY.md#pilot-evaluation) |
| [AUD-VER-03](0d07bcd/VER.md#aud-ver-03) | Verification | Medium | A valid anchor can publish the wrong example | Open | Unassigned | [F08](../VERIFICATION.md#source-to-book) |
| [AUD-VER-04](0d07bcd/VER.md#aud-ver-04) | Verification | Medium | The right diagnostic code can come from the wrong statement | Open | Unassigned | [F08](../VERIFICATION.md#source-to-book) |
| [AUD-VER-05](0d07bcd/VER.md#aud-ver-05) | Verification | Medium | Shared graph preparation can invalidate the numerical oracle | Open | Unassigned | [F01–03](../VERIFICATION.md#numerical-evidence) |
| [AUD-VER-06](0d07bcd/VER.md#aud-ver-06) | Verification | Medium | Hardware evidence lacks a defined observation window | Open | Unassigned | [F06](../VERIFICATION.md#live-qualification) |
| [AUD-SEC-06](0d07bcd/SEC.md#aud-sec-06) | Security and supply chain | Medium | Retain-until-stop can grow without bound | Open | Unassigned | [F05 / M5–6](../FEASIBILITY.md#f05--publication-and-retirement) |
| [AUD-SEC-07](0d07bcd/SEC.md#aud-sec-07) | Security and supply chain | Low | ZIP import copies more than the reviewed files | Open | Unassigned | [M0](../IMPORT.md) |

## Baseline approval

- [x] All nine lenses reviewed the original and revised plans.
- [x] Affected reviewers checked the follow-up changes.
- [ ] Blocking findings resolved or affected scope removed.
- [ ] Open risks and dispositions recorded.
- [ ] ADRs and charter updated consistently.
- [ ] Owner approves baseline. Merge requires manual action.
