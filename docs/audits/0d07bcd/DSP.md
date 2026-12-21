# RFC-0001 independent DSP and real-time review

**Verdict — revise.** The proposed gates can accept a bounded queue with unbounded callback work, a kernel carrying probe history, and a live fallback with no timing evidence. Specify acceptance and rejection cases before authorizing the affected experiments. No implemented defect or missed deadline is asserted.

## Shared finding fields

- Reviewed commit: `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9` (tap/rust-for-audio PR #1)
- Reviewer/lens: independent Codex review, lens 3, DSP/real-time
- Review date: 2026-12-21 UTC
- Status: open for every finding
- Owner: unassigned
- Disposition / rationale: pending owner adjudication
- Resolution PR / commit: none
- Independent re-review evidence: none
- Limitations: documentation-only review of the 18 tracked files. Observations describe gaps in the written gates. Counterexamples are analytical witnesses using hypothetical stages and schedules. No specific Catenae, host, compiler or device behavior is assumed. Closure criteria below concern changes to the plan and the evidence those changes would require later.

<a id="aud-dsp-01"></a>

## AUD-DSP-01 · High · Queue capacity does not bound work per callback

- Requirement/lesson IDs: R4, R5, R8, II.10–11, III.03, III.20, IV.27–30, F05–06, V10–12.
- File and section: [`AGENTS.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/AGENTS.md#L11) callback invariant, [`docs/ARCHITECTURE.md:46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L46) runtime boundaries and [`docs/ARCHITECTURE.md:58–60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) live changes, [`docs/FEASIBILITY.md:11–12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L11-L12) acceptance, [`docs/VERIFICATION.md:22–24`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L22-L24) concurrency through RT.
- Claim / concern: The text requires bounded work, overflow policy and headroom but F06 does not require a bound on events serviced per callback or a combined worst-case workload for each supported profile.
- Evidence and reproduction: Consider a capacity-one queue. After each pop the producer pushes before the next poll. A drain-until-empty consumer can keep going indefinitely without overflowing. Even taking a fixed snapshot can exceed budget if each event splits processing into a new sub-block. At 48 kHz, 32 frames give about 667 microseconds of nominal period, including any concurrent crossfade work. A 512-frame measurement cannot establish that case.
- Impact: Sustained automation can starve rendering or cause underruns precisely during a graph change. Overflow counters alone can stay at zero.
- Proposed resolution: Require an explicit service cap, bounded sub-block count, late-event handling, ordering and a policy for non-coalescible events. Include full acknowledgement queues, transition costs, telemetry and any migration copy in the same admission decision. Defer installation if retirement capacity is unavailable.
- Measurable closure criterion: F05/F06 and V12 require a declared per-profile cap and budget before measurement. Model continuous refill and stalled consumers, assert the cap and no waiting, and record event disposition. Stress the minimum admitted period with maximum admitted work and transition together. Record elapsed tails, maximum, overruns, underruns and rejection of an over-budget case. Limit claims to the measured profile.

<a id="aud-dsp-02"></a>

## AUD-DSP-02 · High · Offline kernel exercise can leak probe history into playback

- Requirement/lesson IDs: R2, R5, IV.16, IV.24, IV.28–30, F03, F05, V08, V14.
- File and section: [`docs/ARCHITECTURE.md:58–60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) kernel preparation and migration, [`docs/CURRICULUM.md:137–143`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L137-L143) allocation through transition, [`docs/VERIFICATION.md:20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L20) and [`docs/VERIFICATION.md:53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L53) reset and continuation.
- Claim / concern: Offline exercise precedes publication, yet the gate never identifies the required state immediately after that exercise. A reset test on a different instance can pass.
- Evidence and reproduction: A one-frame delay initially holding zero consumes a probe ending in 0.5. Publish that exercised instance for a fresh start and feed silence. Its first output is 0.5. A fresh instance gives zero. An identical error can hide in an adapter's pending frames or resampler phase even when the primitive resets.
- Impact: The first live block can contain a test signal or time shift. The active state can differ from the one verified by offline comparison.
- Proposed resolution: Exercise separate mutable storage or restore and verify the entire declared initial state before publication. Distinguish deliberate pre-roll, fresh reset and compatible boundary migration. Include pending samples, phase, automation and delay history in the state definition.
- Measurable closure criterion: F05/V14 require an end-to-end prepare, exercise, publish and continue fixture. With a nonzero probe and subsequent silence, compare the published reset path against a fresh instance across the full delay and buffered tail. Compare migrated output against an uninterrupted stream with known prior history. Deliberately retaining the probe must fail the reset fixture.

<a id="aud-dsp-03"></a>

## AUD-DSP-03 · High · A reference backend has no live admission rule

- Requirement/lesson IDs: R4, R5, III.18–20, IV.26–30, IV.34, F04, F06, V12.
- File and section: [`docs/CHARTER.md:42`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CHARTER.md#L42) success, [`docs/ARCHITECTURE.md:50–53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L50-L53) backends and [`docs/ARCHITECTURE.md:60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L60) failure policy, [`docs/FEASIBILITY.md:10–12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L10-L12) interpreter and RT acceptance, [`docs/ROADMAP.md:11–12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L11-L12) M5–M6.
- Claim / concern: The interpreter is an oracle with no performance claim. The alternatives include running it on JIT unavailability and keeping the old graph after failure. The plan does not define which execution modes are legal when no old graph exists or whether the same graph is admitted separately per backend.
- Evidence and reproduction: Start with no active graph on an interpreter-only platform. A graph may fit the callback budget when specialized and exceed it under interpretation while producing identical samples. A successful offline reference render and a native timing run both pass in this scenario. Neither covers interpreter playback.
- Impact: A fallback can create underruns or replace a working audible revision with an unqualified plan. The user cannot tell whether fallback means offline rendering or continued device playback.
- Proposed resolution: Distinguish compilation failure with an active graph, cold start, unsupported JIT and explicit backend change. Restrict live publication to prepared plans admitted for their actual backend, graph, host profile and transition. Keep offline rendering available and report the audible revision or stopped state.
- Measurable closure criterion: M5/M6 specify a fallback table. F06/V12 require live admission evidence per enabled backend. Inject failure with and without an active graph and an over-budget interpreter. Assert no unadmitted publication, uninterrupted old output where available, visible status and a working offline reference path.

<a id="aud-dsp-04"></a>

## AUD-DSP-04 · Medium · Latency and events lack a shared frame clock

- Requirement/lesson IDs: R3–R5, II.03–06, II.10, III.15, III.26, IV.05, IV.09, IV.30, O3, F01, F06, V08, V13–14.
- File and section: [`docs/ARCHITECTURE.md:26–28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L26-L28) ports, [`docs/ARCHITECTURE.md:46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L46) event offsets and [`docs/ARCHITECTURE.md:60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L60) alignment, [`docs/STYLE_GUIDE.md:6`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/STYLE_GUIDE.md#L6) units, [`docs/FEASIBILITY.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L7) semantic matrix, [`docs/VERIFICATION.md:31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31) partition testing.
- Claim / concern: The plan names rate ratios, latency, layout and sample offsets but does not require a reference clock, phase or fractional alignment policy connecting them. Invariance tests are correctly conditional, leaving block-dependent cases in need of a separate schedule oracle.
- Evidence and reproduction: In interleaved stereo, frame 3 begins at scalar index 6. At twice the host rate, the same instant is local frame 6 with zero phase offset. A three-local-frame delay there contributes 1.5 host frames before any converter delay. Rounding to either whole frame leaves a half-frame error. Separately, a stage holding the first input of each block maps [1, 2, 3, 4] to [1, 1, 1, 1] in one call and [1, 1, 3, 3] in two equal calls. Both outputs can be correct for their schedules.
- Impact: Backends can disagree on event time, routing or transition alignment despite plausible metadata. Comparing only invariant stages can miss altered call boundaries.
- Proposed resolution: Require F01 to state clock and units for every latency and event, local conversion, phase, valid frame counts, buffering, tail and unsupported fractional cases. Define when the original call schedule is observable. Require explicit rejection where alignment cannot be represented.
- Measurable closure criterion: V08/V13/V14 require per-channel tagged impulses, an event on each side of a block boundary and a mixed-rate latency case with predicted host-frame alignment or rejection. Test permitted partitions for invariant stages. For block-dependent stages replay each declared schedule against its own expected trace, including startup and flush, and detect an illegal reblocking change.

<a id="aud-dsp-05"></a>

## AUD-DSP-05 · Medium · A tolerance pass cannot establish strict arithmetic

- Requirement/lesson IDs: R2, R3, R5, II.12, II.19, IV.10, IV.18–20, ADR 0008, F03, V08, V13–14.
- File and section: [`AGENTS.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/AGENTS.md#L12) float preservation, [`docs/ARCHITECTURE.md:58–60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) numerical mode, [`docs/decisions/README.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/decisions/README.md#L14) strict defaults, [`docs/FEASIBILITY.md:9`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L9) agreement, [`docs/VERIFICATION.md:31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31) numerical policy.
- Claim / concern: Tolerances, explicit NaN handling and pinned flags are useful. The gates do not define what strict mode permits for contraction, subnormals or live nonfinite samples, or how to detect a prohibited change that fits a tolerance.
- Evidence and reproduction: In binary32 round-to-nearest, let a = 1 + 2⁻¹³ and b = 1 − 2⁻¹³. The exact product is 1 − 2⁻²⁶. Separate multiply then subtract one gives zero after product rounding. A fused multiply-add with addend −1 gives −2⁻²⁶. An illustrative absolute tolerance of 10⁻⁷ accepts both. Separately, a single NaN entering a recursive filter can leave all subsequent state NaN even with finite controls and later silence.
- Impact: A backend may change a branch or recursive state while passing a short tolerant comparison. Testing invalid controls off-thread does not specify what happens to unexpected stream values.
- Proposed resolution: Define per-mode rounding, contraction, denormal handling and sample-domain assumptions, including the response to nonfinite stream data. Separate operation-level invariants from algorithmic error bounds. Record applicable floating-point environment and compiler settings. Explicitly scope unsupported modes or inputs.
- Measurable closure criterion: ADR 0008 and F03/V08/V14 require a cancellation sentinel with mode-specific allowed results, an underflow case and classification-aware NaN/infinity and recovery fixtures for the declared domain. Require continuation or state comparison and a negative control where a forbidden mode change fails despite small absolute error.

## Assumptions and checks

O2, O3 and O5 remain open. No target size, queue discipline, graph topology, parallel mixing semantics, hard deadline, numerical tolerance or supported mode is treated as settled. The evidence above tests the sufficiency of the proposed acceptance criteria. The checks found a clean working tree, 18 tracked files totaling 610 lines and no whitespace errors in the parent-to-HEAD diff. The clean-tree diff alone would have checked no RFC changes.

Read-only commands run under GNU Bash 5.2.37(1)-release, Git 2.56.1, GNU coreutils 9.7 and GNU findutils 4.10.0, with working directory set by the first line.

```bash
cd /workspace/scratch/rust-for-audio
git rev-parse HEAD && git ls-files && cat AGENTS.md && cat docs/audits/PROTOCOL.md && date -u && git --version && bash --version && nl --version
git status --short && git ls-files | xargs wc -l && for file in AGENTS.md README.md docs/audits/*.md docs/decisions/*.md docs/CHARTER.md docs/VERIFICATION.md; do printf '\n%s\n' "$file"; nl -ba "$file"; done
for file in docs/ARCHITECTURE.md docs/FEASIBILITY.md docs/ROADMAP.md docs/CURRICULUM.md; do printf '\n%s\n' "$file"; nl -ba "$file"; done
for file in docs/CODEX_BOOTSTRAP.md docs/IMPORT.md docs/PEDAGOGY.md docs/PR_BODY.md docs/STYLE_GUIDE.md; do printf '\n%s\n' "$file"; nl -ba "$file"; done && git diff --check HEAD && date --iso-8601 -u && xargs --version && test -d /workspace/scratch/reports-0d07bcd && printf 'report directory exists\n'
git diff --check HEAD^ HEAD && git status --porcelain=v1 && git rev-parse HEAD && git show --no-patch --format='%H %cs' HEAD
```

V01–V17 were not run as implementation or publication checks. This draft contains no workspace, runnable DSP, independent fixtures, device profile, pinned native integration, build workflow or book artifacts. No F01–F08 spikes, external source inspection or timing experiments were performed. The calculations above are derived examples, with no benchmark or test outcome implied.
