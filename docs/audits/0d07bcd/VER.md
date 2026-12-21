# RFC-0001 verification review

**Verdict — revise.** Define what qualifies as a passing check and what proves the requested backend executed. The owner can defer implementation to the relevant pilots. This review found gaps in proposed acceptance criteria, with no demonstrated runtime failure.

## Shared finding fields

- Reviewed commit: `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9` (tap/rust-for-audio PR #1).
- Reviewer/lens: Independent verification engineer, lens 8. Review date 2026-12-21 UTC.
- Status: open for every finding. Severity appears in each heading.
- Owner: unassigned.
- Disposition / rationale: pending owner adjudication.
- Resolution PR / commit: none.
- Independent re-review evidence: pending.
- Limitations: Documentation-only review. Each evidence entry identifies an observed specification gap and a hypothetical reproduction for a future authorized pilot. No workflow, compiler fixture, instrumented callback, Catenae checkout, generated artifact or numerical result was exercised. The tests below are proposed closure criteria.

<a id="aud-ver-01"></a>

## AUD-VER-01 · High · A required check can finish before required jobs

- Requirement/lesson IDs: R6, R7, R8. II.15, III.30, IV.21. M1 and subsequent native, GUI and LLVM matrices.
- File and section: [`docs/VERIFICATION.md:31-35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31-L35) (evidence and CI proposal), [`docs/VERIFICATION.md:49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L49) (matrix), [`docs/ROADMAP.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L7) (M1).
- Claim / concern: The required gate reports whether expensive jobs are needed. There is no requirement that a protected result await and reconcile those jobs at the reviewed revision. The explicit instruction to defer merge when a job is unavailable lacks a pass condition.
- Evidence and reproduction: Suppose a PR changes only a shared lockfile. A classifier correctly reports native validation required, exits successfully and is the only required check. A native runner becomes unavailable or its job skips. The classifier can remain green in either case. An old successful run for the same branch would also be insufficient after an update.
- Impact: A merge or release can show green while the advertised feature has no matching evidence. The same issue affects workflows that build only default features on one host.
- Proposed resolution: Require a final check that runs even on upstream failure or skip. Compare a reviewed table of affected paths, features and targets against successful results for the exact candidate revision and input versions. Include shared dependencies, workflow files, renames and deletions. Require broad checks or block on unknown changes. A cache hit supplies inputs only. Record why any job is inapplicable. Defer branch settings to the owner.
- Measurable closure criterion: At M1, demonstrate with inexpensive simulated job results that a docs-only change passes its applicable checks, shared pin changes select dependent jobs, and each missing, skipped, cancelled, failed, wrong-target or previous-revision required result prevents success. A complete current set passes. Repeat with each real matrix as introduced.

<a id="aud-ver-02"></a>

## AUD-VER-02 · High · Fallback can masquerade as JIT execution

- Requirement/lesson IDs: R3, R5, R8. II.18–19, IV.17, IV.21, IV.26, IV.34. F03, V13–14, M6.
- File and section: [`docs/ARCHITECTURE.md:50-53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L50-L53) (backends), [`docs/ARCHITECTURE.md:58-60`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L60) (old graph on failure), [`docs/FEASIBILITY.md:9`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L9) (F03), [`docs/VERIFICATION.md:25-26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L25-L26) and [`docs/VERIFICATION.md:31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31) (comparisons), [`docs/ROADMAP.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L12) (M6).
- Claim / concern: F03 explicitly requires actual invocation, and fallback is an intended product behavior. The comparison policy provides no way to distinguish which backend and revision produced the samples.
- Evidence and reproduction: First run a gain graph successfully. Request a fresh compilation of an equivalent revision and force lookup failure. Continuing to render the old revision or invoking the interpreter produces the expected samples. Even exact equality and a successful earlier compilation cannot establish execution of the new entry point.
- Impact: A broken compiler or stale publication can evade differential tests while the fallback works correctly.
- Proposed resolution: Separate strict backend tests from recovery tests. Require the former to disable fallback and record the requested revision, artifact identity, actual backend and observed entry-point invocation for each output, using an offline harness. Tie the native baseline to the pinned chain and configuration. Test fallback separately with visibly different old and new gains.
- Measurable closure criterion: At F03, forced lookup failure, interpreter substitution and stale-entry substitution each fail the strict test despite equal samples. A fresh successful run records a matching materialized symbol and invocation with passing output. At M6, recovery passes only with the prescribed audible revision and diagnostic after failure.

<a id="aud-ver-03"></a>

## AUD-VER-03 · Medium · A valid anchor can publish the wrong example

- Requirement/lesson IDs: R1, R2, R6. I.03, I.09–10, I.18. F08, V04–05, V16, M1.
- File and section: [`docs/VERIFICATION.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L7) (source-to-book), [`docs/VERIFICATION.md:16-17`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L16-L17) and [`docs/VERIFICATION.md:28-31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L28-L31) (listing checks and evidence), [`docs/FEASIBILITY.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L14) (F08), [`docs/STYLE_GUIDE.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/STYLE_GUIDE.md#L7) (listing classes).
- Claim / concern: Anchor uniqueness, crate tests and visual inspection do not bind each rendered listing to the intended example, tested target and expected output.
- Evidence and reproduction: Give a file two valid tested gain examples, one doubling and one halving a sample. Change the lesson include to the other unique anchor while keeping its original output and explanation. Both snippets can compile and the layout can remain correct. A second failure mode is rebuilding HTML but reusing a previous PDF after a source change.
- Impact: Readers can reproduce a different result from the published listing even when the source project passes.
- Proposed resolution: Record a lesson/listing identifier, expected source path and anchor, tested target and features, associated output assertion and revision. Compare the resolved text to rendered HTML and PDF using documented normalization for presentational changes. Rebuild from a clean tagged tree and retain artifact digests with test results.
- Measurable closure criterion: F08 demonstrates a passing clean build and rejects a valid-but-swapped anchor, a missing target test and a stale PDF. Failures identify the affected listing. Verify wrapping and selectable text on the exported page.

<a id="aud-ver-04"></a>

## AUD-VER-04 · Medium · The right diagnostic code can come from the wrong statement

- Requirement/lesson IDs: R1, R2, R8. I.09–10, I.12. F08, V06, M1–M2.
- File and section: [`docs/VERIFICATION.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L7) (diagnostic-ID alternative), [`docs/VERIFICATION.md:18`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L18) (V06), [`docs/PEDAGOGY.md:13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L13) (intentional failure and correction), [`docs/ROADMAP.md:7-8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L7-L8) (pilot gates).
- Claim / concern: The diagnostic-ID option permits matching a code anywhere in the fixture. The policy excludes unrelated missing imports but leaves unrelated same-category errors untested.
- Evidence and reproduction: Fix the intentional use-after-move of a sample buffer and introduce a use-after-move of a different local elsewhere. The expected error code can still be present and compilation still fails. This counterexample targets an ID-only assertion, not a reviewed full diagnostic snapshot.
- Impact: The illustrated mistake can become valid while its lesson keeps reporting the expected failure.
- Proposed resolution: Bind the primary diagnostic to a marked source span and category or a reviewed pinned snapshot. Reject unrelated primary errors and compile a corrected counterpart under the same edition, flags, target and dependencies.
- Measurable closure criterion: F08 accepts the intended failure and passing correction. It rejects success in the negative case, the same code at another span, an additional unrelated error and a broken correction. Retain compiler output and the toolchain identity.

<a id="aud-ver-05"></a>

## AUD-VER-05 · Medium · Shared graph preparation can invalidate the numerical oracle

- Requirement/lesson IDs: R2, R3, R5. II.03–05, II.19, III.14, IV.08, IV.16. F01–03, V08, V13–14.
- File and section: [`docs/ARCHITECTURE.md:34-38`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L34-L38) (shared validation and scheduling), [`docs/ARCHITECTURE.md:50`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L50) (interpreter oracle), [`docs/VERIFICATION.md:20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L20), [`docs/VERIFICATION.md:25-26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L25-L26), [`docs/VERIFICATION.md:31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31) (independence), [`docs/VERIFICATION.md:53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L53) (state observability).
- Claim / concern: Independent expected data is required, but the plan does not identify where independent derivation must begin for composition tests. A separate numerical implementation can inherit the system's routing decisions.
- Evidence and reproduction: Swap the channel indices in a shared layout adapter. Feed the same erroneous map into both the compiled path and a NumPy reference. Independent arithmetic, correct per-channel gain tests and pairwise comparisons can agree while the output ports are reversed.
- Impact: All backends can share a semantic error. Reset and state checks can also miss it if their expected data comes through the same adapter.
- Proposed resolution: Include a small set of end-to-end fixtures derived from the input specification and F01 semantics before validation or lowering. Encode explicit channel identities, frame offsets, initial state, latency and expected continuations independently of production mapping and scheduling. Record the shared components of broader randomized tests.
- Measurable closure criterion: For a supported asymmetric stereo case, a distinct impulse per channel and a delayed continuation match independently derived outputs within preset tolerances. Injecting a shared channel swap or one-frame delay error fails the relevant fixture even if all backend outputs agree.

<a id="aud-ver-06"></a>

## AUD-VER-06 · Medium · Hardware evidence lacks a defined observation window

- Requirement/lesson IDs: R2, R5, R6. II.11–12, II.20, IV.30. F06, V11–12, M4.
- File and section: [`docs/FEASIBILITY.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L12) (F06), [`docs/VERIFICATION.md:23-24`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L23-L24), [`docs/VERIFICATION.md:35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L35), [`docs/VERIFICATION.md:53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L53) (RT evidence limits), [`docs/ROADMAP.md:10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L10) (M4), [`docs/CHARTER.md:38`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CHARTER.md#L38) (non-goals).
- Claim / concern: Hardware timing is correctly separated from hosted CI and hard deadlines are disclaimed. The plan leaves the measured population, coverage of transitions and budget evaluation unspecified.
- Evidence and reproduction: A short device run can end before any transition completes. A zero underrun count may describe only steady operation, or a counter the device does not expose. Selecting the budget after examining that run makes a favorable result easy to obtain.
- Impact: Evidence for a particular operating condition can be overstated as support for live changes or a broader device profile.
- Proposed resolution: Separate exploratory calibration from qualification. Before qualification record target/device, build, sample rate, observed block sizes, load, transition count, warm-up, minimum callbacks or duration, timing overhead, available counters, headroom and reject criteria. Distinguish missing telemetry from measured zero. Scope results to the observed profile.
- Measurable closure criterion: F06 records a fresh run against its predeclared profile with callback and completed-transition counts and deadline data. The evidence review rejects an empty transition sample, a profile mismatch or a known over-budget trace. Unavailable counters remain marked unknown. M4 cites only profiles with adequate evidence.

## Assumptions and checks

The checkout represents the supplied RFC commit. Requirements remain draft, ADRs pending, and O2/O5 leave platforms and budgets open. No current protection settings, supported targets or installed build tools were assumed. The review tests whether the written plan could distinguish the proposed counterexamples. Missing future scaffolding is expected under [`docs/PR_BODY.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PR_BODY.md#L11) and [`docs/ROADMAP.md:16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L16).

Read all 18 tracked Markdown files (610 lines). Git reported the requested HEAD and a clean worktree twice. The worktree whitespace check was clean and covered only differences from HEAD. The local link scan found 11 relative inline paths, all present. The row scan found 110 distinct lesson IDs and 17 distinct check IDs. These scans do not verify external URLs, anchors or lesson semantics. V01–V17 were not executed as implementation checks. There is no Cargo workspace, book, workflow, product, test fixture or published artifact in this tree. No spike or external access was attempted.

Exact read-only shell commands in Bash 5.2.37(1)-release, Git 2.56.1, GNU coreutils 9.7 and Python 3.12.14 follow. Each group ran from the checkout entered with `cd /workspace/scratch/rust-for-audio &&`. Review date came from the UTC clock tool.

```bash
git rev-parse HEAD && git status --short && git ls-files && wc -l $(git ls-files) && cat AGENTS.md && cat docs/audits/PROTOCOL.md
for f in README.md docs/{ARCHITECTURE,CHARTER,CODEX_BOOTSTRAP,FEASIBILITY,IMPORT,PEDAGOGY,PR_BODY,ROADMAP,STYLE_GUIDE,VERIFICATION}.md docs/audits/{AUDIT_REGISTER,FINDING_TEMPLATE}.md docs/decisions/*.md; do echo ---$f; nl -ba $f; done
for f in docs/{IMPORT,PEDAGOGY,CURRICULUM}.md; do echo ---$f; nl -ba $f; done
git --version && bash --version && wc --version && nl --version && cat --version && python3 --version && git diff --check HEAD && git log -1 --format='%H %cI' && python3 - <<'PY'
import pathlib,re,subprocess
files=subprocess.check_output(['git','ls-files'],text=True).splitlines()
links=[(f,target) for f in files for target in re.findall(r'\]\(([^)#]+)\)',pathlib.Path(f).read_text()) if '://' not in target]
print(len(links), 'relative links, missing:', [(f,t) for f,t in links if not (pathlib.Path(f).parent/t).is_file()])
for path,pat in [('docs/CURRICULUM.md',r'^\| ((?:I+|IV)\.\d+) \|'),('docs/VERIFICATION.md',r'^\| (V\d+) \|')]:
 ids=re.findall(pat,pathlib.Path(path).read_text(),re.M)
 print(path,len(ids),len(set(ids)))
PY
test -d /workspace/scratch/reports-0d07bcd && echo ready && git status --short && git rev-parse HEAD
```
