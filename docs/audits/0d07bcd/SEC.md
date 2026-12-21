# RFC-0001 security and supply-chain review

**Verdict — revise.** Define the trust and permission gates before M1 public builds. Add explicit safety criteria to the affected spikes before accepting evidence for a native backend. This commit contains documentation only. I found no shipped implementation to assess and make no claim of an existing compromise or unauthorized distribution.

## Shared finding fields

- Reviewed commit: `tap/rust-for-audio` PR #1, `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`, 2026-12-21 UTC.
- Reviewer/lens: independent reviewer, lens 9, security and supply chain.
- Status: open for every finding. Severity is in each heading.
- Owner: unassigned.
- Disposition / rationale: pending owner adjudication.
- Resolution PR / commit: none.
- Independent re-review evidence: none.
- Assumptions reviewed: trusted local author, untrusted files and IPC, public contributions and build outputs, initially undecided licenses and targets, legitimate repeated edits, actual native FFI and in-process JIT. The reference backend remains available. A separate execution environment for the compiler is not assumed.
- Limitations: read-only review of all 18 tracked files. The evidence below identifies omissions in the plan. Counterexamples are hypothetical implementations or inputs, never executed tests. No upstream permissions, dependency contents, target policies, runner configuration or remote settings verified. No feasibility spikes authorized here. V01–V17 could not supply implementation evidence because this commit has no build, workflow, book sources, native artifacts or fixtures. V17 reviewed as policy only.

<a id="aud-sec-01"></a>

## AUD-SEC-01 · High · Release jobs lack a trust boundary for PR outputs

- Requirement/lesson IDs: R6–R8, I.02, I.24, III.30, F08, V16–V17, M1.
- File and section: [`docs/VERIFICATION.md:29`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L29), [`35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L35) supply chain and CI, [`docs/FEASIBILITY.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L14) F08, [`docs/ROADMAP.md:37`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L37), [`51`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L51) releases and public CI.
- Claim / concern: Read permissions, fork secret restrictions and reviewed action pins protect some inputs. They do not specify which jobs can supply executable tools, generated pages or caches to a publisher. A tag alone does not bind published bytes to a reviewed build.
- Evidence and reproduction: Trace a PR that changes a plot generator while preserving OS, compiler and lock hash. A publisher that downloads that run's outputs for convenience can publish unreviewed content even with zero secrets in the PR job. No actual cache access across branches is assumed. F08 asks for caching and timing evidence without testing the trust boundary.
- Impact: A low-privilege build could influence trusted publication or run tooling with deploy authority.
- Proposed resolution: Treat all unreviewed code as untrusted, including same-repository PRs. Use isolated disposable runners, read-only access and no deployment credentials or persisted checkout credentials. For publication, rebuild from an approved immutable revision using verified inputs in a separate trust domain. Grant deployment rights only to a job that verifies the artifact digest and build identity and does not execute project code.
- Measurable closure criterion: Add an F08 workflow review and dry-run fixture. Show the effective PR permissions, no path from PR-produced caches or artifacts to privileged execution, rejection of a substituted artifact or wrong revision, and a successful clean publish rehearsal with recorded commit, tool digests and output digest.

<a id="aud-sec-02"></a>

## AUD-SEC-02 · High · Local-only Catenae use lacks a release exclusion test

- Requirement/lesson IDs: R3, R5–R7, II.15–II.20, III.30, IV.17, IV.34, F01, F04, V17.
- File and section: [`README.md:20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/README.md#L20) licensing, [`docs/CURRICULUM.md:67`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L67) Volume II gate, [`docs/FEASIBILITY.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L7), [`10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L10) permissions and packaging, [`docs/ROADMAP.md:10-12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L10-L12), [`37`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L37) milestones and releases, [`docs/VERIFICATION.md:29`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L29), [`35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L35) V17 and CI.
- Claim / concern: The owner permission rule is clear. Its local-only branch has no check that releases, CI artifacts, diagnostics and caches exclude restricted content. Package version pins alone also leave the identity of downloaded native binaries unspecified.
- Evidence and reproduction: Consider locally authorized testing of a template chain with no right to redistribute binaries. A package can omit the dependency source tree while still carrying a compiled native bridge. A generated report can include upstream snippets. An ordinary launch smoke test and version list would miss both cases. No actual license terms inferred.
- Impact: The local-only path could produce a public artifact beyond documented permission or lead to irreproducible dependency selection.
- Proposed resolution: Record authorized uses separately for local builds, CI access, caching, excerpts and source/binary distribution. Inventory shipped and build-only inputs, including transitive native libraries and publishing tools, with source, immutable revision or authenticated digest, notices and approval. Default unknown rights to exclusion from release. Keep restricted builds and outputs local. Label unsupported release features.
- Measurable closure criterion: Require F01/F04 and V17 to record an owner-reviewed rights matrix and package inventory. In a synthetic local-only configuration, build a clean distributable without restricted inputs and demonstrate rejection of a disallowed binary, snippet or mismatched download digest. Require permission evidence before enabling the corresponding distribution.

<a id="aud-sec-03"></a>

## AUD-SEC-03 · High · The FFI handoff needs an explicit ownership and failure contract

- Requirement/lesson IDs: R3, R5, II.09, II.14–II.17, IV.23–IV.24, F02, F05, V09–V10, V13.
- File and section: [`docs/ARCHITECTURE.md:46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L46), [`52`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L52), [`58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58) runtime, C ABI and ownership, [`docs/FEASIBILITY.md:8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L8) F02, [`docs/VERIFICATION.md:21-25`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L21-L25), [`53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L53) safety and concurrency.
- Claim / concern: F02 asks for invalid cases and review but does not say what must be established about foreign pointer retention, overlap, unwind handling or moving an opaque owner between threads.
- Evidence and reproduction: A single-thread impulse test can pass for a handle that retains borrowed scratch after return or must be destroyed on its creating thread. The architecture prepares on a worker, processes on audio and reclaims on a worker. Exclusive access alone cannot establish that those moves are allowed. A fixed shape also leaves in-place versus disjoint ranges undecided.
- Impact: A wrapper could expose an unsound safe API, or a foreign failure could terminate processing despite the intended recovery path.
- Proposed resolution: Require a per-entry contract for valid sizes and alignment, initialized storage, overlap, borrow duration, ownership and partial initialization, failure status, panic/exception containment and permitted threads for all operations including destruction. Distinguish transfer from sharing. If transfer lacks proof, keep the handle thread-confined and scope the demo accordingly.
- Measurable closure criterion: Require independent review of the contracts and actual native assumptions before F02 acceptance. Add compile-time trait checks for the selected thread policy, checked-boundary negative tests before unsafe calls, and permitted failure injection covering initialization and cleanup. Verify one destruction per initialized handle on an allowed thread, no cross-boundary unwind and defined output on error. Do not invoke undefined behavior as a negative test.

<a id="aud-sec-04"></a>

## AUD-SEC-04 · High · Graph limits do not specify when to bound expanded work

- Requirement/lesson IDs: R4–R5, III.02, III.08, III.16–III.18, IV.03–IV.09, IV.26, F03, F07, V14–V15.
- File and section: [`docs/ARCHITECTURE.md:19-28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L19-L28), [`64`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L64) conceptual grammar and threat model, [`docs/FEASIBILITY.md:9`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L9), [`13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L13) malformed expression and IPC tests, [`docs/VERIFICATION.md:26-27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L26-L27) compiler and GUI.
- Claim / concern: Size, depth and compile budgets are named, but there is no requirement to apply bounds before recursive decoding, migration, allocation or submission to the in-process compiler.
- Evidence and reproduction: A depth check on the completed AST is too late for a decoder that already exhausted its stack. Under the proposed grammar, if nesting is allowed, ten individually permitted 2× oversampling stages imply a 1,024× inner rate. Local parameter checks and a small node count would both pass. This is conditional on the supported subset, with no claim about Catenae's API.
- Impact: A file or IPC message could exhaust process resources before rejection, taking down the current audio graph. Dropping stale compilation results does not bound outstanding work.
- Proposed resolution: Bound bytes and nesting at ingress, enforce checked aggregate rate, block, workspace and work limits during validation, restrict queued and concurrent jobs, and admit only validated typed values to code generation. Restrict unsupported combinations. If an in-process compile cannot be bounded adequately, keep that input class on a bounded reference path or reject it.
- Measurable closure criterion: F03/F07 must declare limits and test each at the boundary and just beyond, including a valid-looking over-budget composition, arithmetic overflow, oversized migration and a burst of edits. Record maximum queued work and allocations. Rejected input must trigger no native compilation or graph replacement.

<a id="aud-sec-05"></a>

## AUD-SEC-05 · High · Native execution policy is checked too late

- Requirement/lesson IDs: R5, R7, IV.14, IV.17, IV.21, IV.31, IV.33, F03–F04, V14.
- File and section: [`docs/ARCHITECTURE.md:53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L53), [`64`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L64) JIT and threat model, [`docs/FEASIBILITY.md:9-10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L9-L10), [`16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L16) F03/F04, [`docs/CURRICULUM.md:127-134`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L127-L134), [`144-146`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L144-L146) native execution and later security audit.
- Claim / concern: F03 can call native code independently of F04's policy review. The first explicit W^X audit comes after execution and caching in the lesson sequence. Neither spike requires a negative test for unauthorized symbol resolution or executable memory denial.
- Evidence and reproduction: A numerically correct gain function can pass F03 while its code pages remain writable during execution. The same successful test tells nothing about whether a missing symbol would be resolved through an ambient library. These are untested possibilities, not observations about ORC.
- Impact: A successful prototype could be mistaken for evidence that native execution is permitted and confined to the intended dependencies.
- Proposed resolution: Make a minimal target policy a prerequisite to the first native call. Require controlled compiler inputs and library paths, explicit symbol allowlists, approved write-to-execute transitions and a defined denial path. Disable persistent executable caches until their provenance and integrity are established. Keep IV.33 as a full re-audit.
- Measurable closure criterion: F03/F04 evidence must show the selected target's memory protections during emission and execution, refusal of an unapproved symbol and behavior under denied executable memory. No failed kernel may be invoked or published. Unsupported targets must visibly retain the old graph, use reference execution or report unavailability.

<a id="aud-sec-06"></a>

## AUD-SEC-06 · Medium · Retain-until-stop can grow without bound

- Requirement/lesson IDs: R5, IV.26–IV.30, F05–F06, V10, V12, V14.
- File and section: [`docs/FEASIBILITY.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L11) F05 fallback, [`docs/decisions/README.md:13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/decisions/README.md#L13) ADR 0007, [`docs/ARCHITECTURE.md:58-64`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58-L64) retirement and resource budgets.
- Claim / concern: The fallback preserves code lifetime by retaining kernels until stop, without specifying an admission limit or forcing a stop.
- Evidence and reproduction: In a long-running stream, publish one distinct kernel per completed acknowledgment. Queue occupancy can stay at one while N retired kernels retaining B bytes apiece consume N × B bytes. No stale jobs or stalled callback are required.
- Impact: Even a trusted editing session can exhaust memory. A forced early unload under pressure would undermine the lifetime guarantee.
- Proposed resolution: Cap retained code, state and pending transitions by count and bytes. Reserve capacity before admission. At capacity, reject further edits or require controlled quiescence and restart. Keep code alive through any state destructor that needs it.
- Measurable closure criterion: F05 must exercise more replacements than the cap, including a pending crossfade and shutdown without another callback. Demonstrate bounded retained bytes, no callback destruction, and exactly-once worker reclamation after quiescence, with code unloaded last.

<a id="aud-sec-07"></a>

## AUD-SEC-07 · Low · ZIP import copies more than the reviewed files

- Requirement/lesson IDs: R7–R8, M0 import procedure, no lesson.
- File and section: [`docs/IMPORT.md:3-6`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/IMPORT.md#L3-L6), [`20-26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/IMPORT.md#L20-L26) authenticated ZIP fallback.
- Claim / concern: The recursive copy accepts hidden files and subdirectories from the extraction directory before any staged review. The two staged checks cover only a summary and whitespace.
- Evidence and reproduction: Compare the source of the copy on line 21 with the staged paths on line 22. An extraction containing unrelated repository metadata could modify local checkout metadata without appearing in either staged check. No suspicious archive is alleged. The empty-repository precondition no longer applies to this PR, limiting exposure.
- Impact: Someone reusing the fallback could alter local Git settings or publish unrelated content under `docs/`.
- Proposed resolution: Retire the one-time fallback or verify a trusted manifest before copying only listed regular files into a fresh checkout. Reject metadata, unexpected paths and links. Review the complete staged diff before pushing.
- Measurable closure criterion: Remove the live instructions or demonstrate in a disposable offline fixture that extra files, links and metadata are rejected before copying and the staged set matches the reviewed manifest.

## Commands and outcomes

All commands below ran in Bash 5.2.37(1)-release from `/workspace` in separate shell invocations, with Git 2.56.1 and GNU coreutils 9.7. All returned zero. The branch was clean, HEAD matched the assigned revision, 18 tracked files were read (610 lines), and the parent diff passed the whitespace check. The last search cross-checked policy locations. The report is separate from the checkout.

```bash
cd /workspace/scratch/rust-for-audio && git rev-parse HEAD && git ls-files && wc -l $(git ls-files) && cat AGENTS.md docs/audits/PROTOCOL.md
cd /workspace/scratch/rust-for-audio && for file in README.md docs/{ARCHITECTURE,CHARTER,CODEX_BOOTSTRAP}.md docs/audits/{AUDIT_REGISTER,FINDING_TEMPLATE}.md docs/decisions/*.md; do printf '\n%s\n' "$file"; nl -ba "$file"; done
cd /workspace/scratch/rust-for-audio && for file in docs/{CURRICULUM,FEASIBILITY,IMPORT,PEDAGOGY,PR_BODY,ROADMAP,STYLE_GUIDE,VERIFICATION}.md; do printf '\n%s\n' "$file"; nl -ba "$file"; done
cd /workspace/scratch/rust-for-audio && git --no-optional-locks status --short --branch && git --version && bash --version && nl --version && date -u && git log -1 --format='%H %cI %s' && git diff HEAD^ HEAD --check && git diff HEAD^ HEAD --stat
test -d /workspace/scratch/reports-0d07bcd && test ! -e /workspace/scratch/reports-0d07bcd/SEC.md && cd /workspace/scratch/rust-for-audio && git grep -n -E 'retain kernels|local-only|pinned binaries|provenance|untrusted|reclamation|W\^X|Send/Sync|secret' HEAD
```
