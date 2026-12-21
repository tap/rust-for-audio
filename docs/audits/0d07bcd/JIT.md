# RFC-0001 compiler engineer review

**Verdict — revise.** The architecture identifies the right primary route, but several acceptance checks could succeed while the claimed live path remains untested. Amend the evidence gates now. Collect implementation evidence only in separately authorized work.

## Shared finding fields

- Reviewed commit: `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9` (tap/rust-for-audio PR #1), 2026-12-21 UTC.
- Reviewer/lens: independent compiler engineer, lens 5. Severity appears in each heading.
- Status: open for every finding.
- Owner: unassigned.
- Disposition / rationale: pending owner adjudication.
- Resolution PR / commit: none.
- Independent re-review evidence: none.
- Limitations: read-only review of all 18 tracked files, 610 lines. The gaps are observations about requirements and tests. Counterexamples below are hypothetical designs or mathematical examples. No claim about a specific Catenae implementation, LLVM version, ABI or observed runtime failure. Each closure criterion describes the gate to add to the RFC and what a later implementation must demonstrate.

<a id="aud-jit-01"></a>

## AUD-JIT-01 · High · Prove which compiler and kernel ran

- Requirement/lesson IDs: R3, R5, R6, R8 · III.27, IV.17, IV.21, IV.34 · F01–04, V13–14, M0a/M6, ADR 0006.
- File and section: [`docs/FEASIBILITY.md:7–10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L7-L10), [`16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L16) (F01–04), [`docs/ARCHITECTURE.md:52–54`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L52-L54) (Backends), [`docs/ROADMAP.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L12) (M6), [`docs/CURRICULUM.md:149`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L149) (primary path).
- Claim / concern: F03 correctly requires an embedded frontend and disallows passing off subprocess compilation as in-memory. Its acceptance evidence still lacks a check tying the virtual source through Clang and ORC to the function actually called. F04's package smoke test need not compile anything.
- Evidence and reproduction: suppose a harness emits a valid module but calls the separately linked C++ baseline on lookup failure. Matching output, diagnostics, repeated compile timings and absence of a temporary shared library could all be recorded. A development SDK could also supply headers absent from a package that only tests startup.
- Impact: a false pass would conceal the main R5 feasibility risk. A direct-IR gain example, reference fallback or external compiler cannot establish this claim.
- Proposed resolution: require a forced JIT A mode with fallback disabled, a pinned F01 subset, separate native control and per-job evidence connecting generated source, frontend invocation, verified module, ORC definition and invoked entry. Record frontend/resource directory, include roots, macros, SDK/runtime and dependency reads. Repeat on the proposed installed target with only declared prerequisites.
- Measurable closure criterion: F03/F04 and M6 require two distinct structural specializations with distinguishable expected outputs, recorded provenance through the actual call, zero external compiler invocations and zero generated shared libraries. Remove the generated entry or a required header in a test fixture. Forced mode must fail the test without a successful render. Record an interpreter-only package separately.

<a id="aud-jit-02"></a>

## AUD-JIT-02 · High · Link and initialize every reachable dependency before publication

- Requirement/lesson IDs: R3, R5, R8 · II.14–16, IV.17, IV.21, IV.26–28, IV.33 · F03, F05–06, V09, V12, V14.
- File and section: [`docs/ARCHITECTURE.md:46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L46), [`53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L53), [`58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58) (Runtime boundaries, Backends, Kernel ABI), [`docs/FEASIBILITY.md:9–12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L9-L12) (F03–06), [`docs/VERIFICATION.md:24–26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L24-L26) (V12–14).
- Claim / concern: explicit resolution and full materialization are required. The plan gives no acceptance test for transitive runtime symbols, deferred initialization or lookup across generations.
- Evidence and reproduction: imagine revisions A and B exporting the same process name in a shared search scope. A successful lookup may select A. In a separate case a branch activated only by the first parameter event calls a helper with guarded first-use initialization. Offline silence can leave that path untouched even if every ORC entry was linked.
- Impact: the audible code can differ from the reported revision, or first-use work can block the audio thread. A successful offline call cannot establish readiness.
- Proposed resolution: specify per-generation definition ownership and lookup scope, a closed list of host/runtime imports and a prepublication audit of emitted references. Require eager materialization, relocations and necessary initialization on the worker. Reject unaudited lazy paths, including runtime stubs and guarded initialization. Define rollback for failed preparation.
- Measurable closure criterion: V14 checks overlapping generations with identical export names and different results. A missing or forbidden helper fails before publication while the old kernel continues. A deliberately deferred helper is detected or rejected. V12 traces first use of each admitted control path with zero callback resolution, materialization or initialization events, plus manual review of coverage.

<a id="aud-jit-03"></a>

## AUD-JIT-03 · High · State can outlive the code needed to destroy it

- Requirement/lesson IDs: R3, R5, R8 · II.16–17, IV.23–24, IV.27–30, IV.33 · F02, F05, V09–10, V14, ADR 0007.
- File and section: [`docs/ARCHITECTURE.md:28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L28), [`52`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L52), [`58–60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) (state compatibility, actual C++ bridge, Kernel ABI), [`docs/FEASIBILITY.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L11), [`16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L16) (F05), [`docs/ROADMAP.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L12), [`46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L46) (M6 and lifetime risk).
- Claim / concern: the C bridge names destroy. The JIT descriptor names process/reset and sizes but leaves construction, destruction, migration eligibility and dependency lifetime implicit. F05 allows toys without requiring a later stateful generated-code test.
- Evidence and reproduction: consider two layouts with identical IDs, schema, rate and sizes. A delay state holds a pointer into its own workspace. Copying its representation can retain the retired workspace address. A deferred destructor or deleter may itself reside in retired code. Neither case needs concurrent audio access.
- Impact: retirement after the last process call can still leave dangling state or call unloaded code. A scalar toy with trivial cleanup misses both cases.
- Proposed resolution: require an explicit lifecycle and ownership contract for all code, runtime resources, state and workspace, including partially prepared and cancelled jobs. Permit migration only for proven self-contained representations or reviewed bounded export/import. Default to reset or controlled restart. Retain the owning generation through final destruction and deinitialization on the worker.
- Measurable closure criterion: add a mandatory M6 follow-up to toy F05 using a real stateful JIT A chain and an adversarial pointer-bearing fixture. Demonstrate rejected unsafe migration, validated continuation or deliberate reset, exactly-once cleanup before removal, and no accesses after retirement across failed preparation, stale jobs, transitions and shutdown. If removal cannot be established, document a bounded retention/stop policy and withhold the unload claim.

<a id="aud-jit-04"></a>

## AUD-JIT-04 · High · Cache hits need the same target and ABI checks as fresh code

- Requirement/lesson IDs: R5, R6 · IV.11, IV.20, IV.23, IV.25, IV.31 · F03–04, V14, ADR 0006.
- File and section: [`docs/CURRICULUM.md:133–138`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L133-L138), [`144`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L144) (target, ABI, caching), [`docs/ARCHITECTURE.md:28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L28), [`53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L53), [`58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58) (specialization, target, descriptor), [`docs/VERIFICATION.md:3`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L3), [`26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L26), [`35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L35) (pins, V14 and CI).
- Claim / concern: “target/version/semantic keys” and “cache/revision” leave the reusable artifact and its compatibility test undefined. CI dependency caching addresses a separate concern.
- Evidence and reproduction: two hosts can share a target triple and support different instructions. Reusing object code specialized for the first host can fault on the second. Even in one process, changing a generator macro, static block size or contraction policy can change code while the graph text and compiler version stay constant.
- Impact: wrong output, invalid state access or an illegal instruction can occur on a nominally successful cache hit. A graph revision number cannot validate machine code.
- Proposed resolution: specify the cache layer or explicitly defer reuse. Derive identity from canonical structural inputs, generator and transitive dependency content, compiler/build and effective flags, target data layout, CPU features, numerical mode, ABI and state schema. Keep runtime controls and live addresses out of reusable code. Validate the calling convention, descriptor layout, host capabilities and binding lifetime before any execution, including offline probes.
- Measurable closure criterion: V14 requires a cold/warm pair with identical continuation results and a table of one-field changes that must miss or reject before invocation, including reduced host features, ABI/layout mismatch and changed headers. A modulation-only change must reuse eligible code and apply the new value. Test stale jobs independently of cache identity.

<a id="aud-jit-05"></a>

## AUD-JIT-05 · Medium · Give strict optimization a falsifiable numerical contract

- Requirement/lesson IDs: R2, R3, R5 · II.19, IV.05, IV.10, IV.18–20 · F03, V08, V13–14, ADR 0008.
- File and section: [`AGENTS.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/AGENTS.md#L12) (float semantics), [`docs/ARCHITECTURE.md:60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L60) (strict defaults), [`docs/decisions/README.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/decisions/README.md#L14) (0008), [`docs/VERIFICATION.md:31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31), [`53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L53) (numerical comparisons).
- Claim / concern: differential tolerances govern outputs but cannot establish whether an optimizer respected a prohibited transformation. Strict defaults have no cross-backend definition for contraction or the runtime floating-point environment.
- Evidence and reproduction: in binary32 with round-to-nearest, take a = 1 + 2⁻¹³, b = 1 − 2⁻¹³, c = −1. The exact product is 1 − 2⁻²⁶. Rounding the product first gives 1 and then zero after addition. A single fused rounding gives −2⁻²⁶. An absolute tolerance of 10⁻⁷ would accept both. This is an illustrative tolerance.
- Impact: comparing two builds sharing the same contraction behavior may miss a change from the specified stage arithmetic. Feedback can propagate that difference.
- Proposed resolution: define the allowed operations, fusion boundaries, rounding, subnormal and nonfinite policies per numerical mode. Record effective frontend, optimization and target settings and worker/callback environments. Separate a transformation check from the DSP error budget.
- Measurable closure criterion: ADR 0008 and V14 require an expected result or permitted set for the witness, subnormal and feedback fixtures on each supported mode. Check emitted IR or instructions for prohibited changes. A deliberately disallowed transformation must fail the contract check even when the waveform tolerance passes.

<a id="aud-jit-06"></a>

## AUD-JIT-06 · Medium · Make compilation failure outcomes observable

- Requirement/lesson IDs: R4, R5 · III.20, IV.26–28, IV.34 · F03–05, V14, M6.
- File and section: [`docs/CHARTER.md:42`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CHARTER.md#L42) (Success), [`docs/ARCHITECTURE.md:53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L53), [`58–60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) (availability and replacement), [`docs/ROADMAP.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L12), [`44`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L44) (fallback), [`docs/CURRICULUM.md:139–141`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L139-L141), [`147`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L147) (jobs and recovery).
- Claim / concern: the text permits visible failure or reference execution when unavailable and requires the old graph to remain active after compilation failure. No test distinguishes startup, live edits and obsolete job errors.
- Evidence and reproduction: with A audible, start B, then successfully install C before B fails. An error handler that publishes reference B or marks current C failed could evade a test checking only stale successful results. At first startup there is no A to preserve.
- Impact: a failed job can roll back a newer graph or misreport what the user hears. A render can appear to demonstrate JIT success while running the reference path.
- Proposed resolution: define outcomes for no active kernel, failed live edit, stale failure and explicit reference selection. Attach requested revision, active revision, backend and failure stage to diagnostics. Keep fallback selection separate from forced JIT verification.
- Measurable closure criterion: V14 injects frontend, link and preparation failures at startup and during playback, including the A/B/C order above. Assert exact active backend/revision, reference availability, diagnostic attribution and unchanged continuation of the surviving kernel.

<a id="aud-jit-07"></a>

## AUD-JIT-07 · Medium · Clarify the first executable compiler labs

- Requirement/lesson IDs: R1, R5, R6 · IV.12–17, IV.20–23, IV.33 · ADR 0006.
- File and section: [`docs/CURRICULUM.md:3`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L3), [`110`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L110), [`125–136`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L125-L136), [`146`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L146), [`149`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L149) (prerequisites and Volume IV), [`docs/CHARTER.md:26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CHARTER.md#L26) (P4), [`docs/PEDAGOGY.md:10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L10), [`28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L28) (setup and baseline).
- Claim / concern: IV.14 promises a compiled differential test, followed by block and stateful kernels. Embedded Clang, target checks, ORC execution and the kernel ABI arrive later. The required execution route for those labs is unspecified.
- Evidence and reproduction: a reader using only the named IV.12–13 IR verification and bindings outcomes still needs a callable execution harness for IV.14. Choosing direct DSP lowering as the mandatory bridge would silently make the optional comparative track a prerequisite.
- Impact: the reader can conflate scalar IR exercises with evidence for R5, or need untaught execution and ABI machinery.
- Proposed resolution: state whether each lab verifies IR, calls an offline fixture or runs JIT A. Supply an explained, tested baseline harness for early calls with target, ABI and lifetime checks in force from first execution. Reserve actual pipeline credit for IV.17 plus IV.21 and the integrated capstone.
- Measurable closure criterion: specify the harness and prerequisites in the curriculum. A later clean-snapshot run must complete IV.14–16 without the optional domain-lowering backend, name its execution path and carry no JIT A success label.

## Assumptions and checks

I treated R5 as requiring actual Catenae through embedded Clang and ORC on a declared supported target. P4 and ADRs 0006–0008 remain proposals. A restricted subset, local-only dependency, disabled cache or explicit stop/restart can be valid if documented and reflected in claims. The platform, pins and permissions remain open. I reviewed the acceptance plan without assuming that a particular runtime helper or pointer-bearing state is present in Catenae.

Commands in Bash 5.2.37(1)-release on x86_64 Linux, Git 2.56.1, GNU coreutils 9.7, Python 3.12.14. The first command established the working directory for each review block.

```sh
cd /workspace/scratch/rust-for-audio
git rev-parse HEAD && git status --short && git ls-files && git ls-files -z | xargs -0 wc -l && cat AGENTS.md docs/audits/PROTOCOL.md && date -u && git --version
for file in README.md docs/ARCHITECTURE.md docs/CHARTER.md docs/CODEX_BOOTSTRAP.md docs/CURRICULUM.md ; do echo "$file"; nl -ba "$file"; done
for file in docs/FEASIBILITY.md docs/IMPORT.md docs/PEDAGOGY.md docs/PR_BODY.md docs/ROADMAP.md docs/STYLE_GUIDE.md docs/VERIFICATION.md docs/audits/AUDIT_REGISTER.md docs/audits/FINDING_TEMPLATE.md docs/decisions/README.md docs/decisions/TEMPLATE.md ; do echo "$file"; nl -ba "$file"; done
git rev-parse HEAD && git status --short && git diff --check HEAD && git diff-tree --check --root HEAD && git status --porcelain && git --version && bash --version && nl --version && date -u && python3 --version && python3 - <<'PY'
import pathlib,re
links=re.findall(r'\]\(([^)]+)\)', pathlib.Path("README.md").read_text())
missing=[link for link in links if not pathlib.Path(link).is_file()]
print(len(links),missing)
PY
ls -ld /workspace/scratch/reports-0d07bcd
git grep -nEi 'cache|migrat|materializ|unload|fallback|Clang|numerical mode|strict float' -- AGENTS.md README.md docs
```

HEAD matched twice. Both status formats were clean. Whitespace checks reported no errors. All 11 README link targets existed. The inventory, file reads and keyword search succeeded. V01–V17 implementation and publishing checks were inapplicable to the documentation-only tree ([`docs/PR_BODY.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PR_BODY.md#L11), [`docs/VERIFICATION.md:37–49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L37-L49)). No pinned source, compiler experiment, dependency inspection, generated artifact, hardware test or feasibility spike was attempted. No repository changes or external publication.
