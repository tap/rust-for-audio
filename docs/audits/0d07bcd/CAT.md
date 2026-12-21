# RFC-0001 independent review · Catenae

**Verdict — revise.** Clarify what earns a Catenae support claim at M0a and how it constrains later lessons. The draft correctly labels its grammar a hypothesis. The findings concern acceptance rules. None establishes an upstream defect or requires executing a spike to revise this RFC.

## Shared finding fields

- Reviewed commit — `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`, tap/rust-for-audio PR #1, 2026-12-21 UTC.
- Reviewer/lens — independent read-only reviewer, lens 4, Catenae specialist.
- Status — open for every finding. Owner — unassigned. Disposition / rationale — pending owner adjudication. Resolution PR / commit — none. Independent re-review evidence — none.
- Assumptions reviewed — R3 and R5 require execution of actual C++ Catenae. The Rust stage model, reference interpreter, project text format and generated C++ have separate contracts. No identity of syntax, routing, memory representation or optimization behavior follows from similar names. ADRs 0003, 0004 and 0009 are pending.
- Limitations applying throughout — all 18 tracked files reviewed. No authorized Catenae pin supplied in this revision, no external source inspected, no license determination, no spike authorized. Examples below are analytical counterexamples to the proposed gates. All suggested native tests are future work contingent on authorization, access and pinned source. M0 closure means correcting the gate and independently reviewing it. M0a and later evidence remains required for actual claims.

<a id="aud-cat-01"></a>

## AUD-CAT-01 · High · A serial smoke test can pass without verifying the recursive operators

- Requirement/lesson IDs — R3–R5, R8, O3, F01, V13–14, II.03–04, II.18–19, III.14–15, III.27, IV.05.
- File and section — [`docs/FEASIBILITY.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L7) F01, [`docs/ARCHITECTURE.md:14–28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L14-L28) Source of truth, [`docs/CURRICULUM.md:48–49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L48-L49), [`87–89`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L87-L89), [`101`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L101), [`106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L106) lab and gate rows, [`docs/VERIFICATION.md:25–26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L25-L26), [`31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31) check matrix.
- Claim / concern — F01 requires a cited semantic matrix but only one reproducible native chain test. No rule ties each enabled recursive form to a distinguishing native fixture. Volume III can pass its reference-render gate while presenting routing as verified.
- Evidence and reproduction — choose a serial chain for F01. Swapping the parallel branches in the editor's mapping or discarding a buffered remainder at each host boundary leaves that chain's observations unchanged. Even a symmetric parallel example can hide a swap. These are hypothetical mapping faults. F01's source inspection and later general differential tests are useful but do not require these distinctions.
- Impact — the editor, Rust reference and generator could agree on the same incorrect mapping. The green chain test cannot support claims about `parallel`, `align`, `steady` or `with_block`.
- Proposed resolution — tie each supported form to the pin, upstream source location, permitted shapes, expected observations and native fixture ID. For parallel, derive the input-to-output map and meaning of alignment from source. Use distinguishable channel impulses and unequal branch responses, exercising supported alignment choices. For each block form, record admissible lengths, startup, output count, latency, remainder, reset and drain behavior. Exercise valid boundaries and a continuation after a boundary impulse. Reject unsupported shapes before calling native code. Compare partitions only when guaranteed. Mark unevidenced forms model-only or unavailable in export.
- Measurable closure criterion — F01 and the III gate require a row and fixture for every form claimed verified. On the authorized pin, a swapped-route mapping and a wrong boundary policy each fail a named comparison, or the corresponding form is explicitly excluded and export rejects it. Record expected and observed channel/frame traces.

<a id="aud-cat-02"></a>

## AUD-CAT-02 · High · F02 misses cross-handle state and workspace isolation

- Requirement/lesson IDs — R3, R5, F01–02, V09, V13, II.08, II.15–17, III.23, IV.23–24.
- File and section — [`docs/FEASIBILITY.md:7–8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L7-L8) F01–02, [`docs/ARCHITECTURE.md:28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L28), [`52`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L52), [`58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58) storage and ABI, [`docs/CURRICULUM.md:60–62`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L60-L62) bridge and independent streams, [`docs/VERIFICATION.md:25`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L25), [`53`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L53) V13 and continuation comparison.
- Claim / concern — F02 asks for identical reset/impulse tests, invalid cases and memory review. It never requires exercising two handles together or establishing which storage the pin actually allows them to share.
- Evidence and reproduction — suppose a bridge keys a mutable delay line by configuration. Create one handle, reset it, run a complete impulse response, destroy it, then repeat in the other language. Both runs can match a direct native reference. With two live handles sharing the configuration, processing or resetting B between A's excitation and continuation can alter A. This counterexample requires no concurrent calls.
- Impact — II.17 could teach a wrapper that leaks history across streams. Treating retained workspace as disposable scratch could similarly corrupt subsequent blocks. Actual allocation and retention rules remain unknown.
- Proposed resolution — F01 should identify the supported stateful primitive, configuration mutability, state ownership, workspace size/alignment, initialization, retention, permitted aliasing and sharing from pinned evidence. Record opaque details as such. F02 should use direct native instances as controls, interleave A and B through the bridge, reset or destroy B and compare A's continuation. If configuration sharing is unsupported, use independent owned instances and scope II.17 accordingly.
- Measurable closure criterion — F02 requires a reviewed per-resource ownership table and a two-instance trace. Both streams must match isolated native runs through reset, destruction of the peer and continuation under declared tolerances. A deliberately shared delay history must fail that test. Unsupported sharing is disallowed by the wrapper contract.

<a id="aud-cat-03"></a>

## AUD-CAT-03 · Medium · The proposed text syntax loses chain grouping

- Requirement/lesson IDs — R4–R5, O3, ADR 0004, III.12–13, III.17, III.27, IV.02–04.
- File and section — [`docs/ARCHITECTURE.md:14–26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L14-L26) Source of truth, [`docs/CURRICULUM.md:91–92`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L91-L92), [`101`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L101), [`115–117`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L115-L117) text, export and structural equality.
- Claim / concern — the conceptual binary chain production does not encode grouping. The RFC also requires structural round trips and conditions flattening on evidence.
- Evidence and reproduction — with three primitive tokens the production admits both trees `Chain(Chain(a,b),c)` and `Chain(a,Chain(b,c))` for `a|b|c`. These are explanatory tree labels. Both process left to right. Choosing a left-associative parser alone loses the second tree on re-import.
- Impact — a round trip may change the hierarchy and the node to which state or diagnostics attach, even if sample outputs happen to agree.
- Proposed resolution — define grouping or a restricted canonical tree in the project's own grammar, state the equality and ID policy, then map permitted trees to the pinned C++ subset separately. Do not assume upstream provides a standalone textual parser.
- Measurable closure criterion — specify fixtures for both trees. Each permitted tree round-trips structurally under the declared identity policy. An unrepresentable tree is rejected before export unless a documented equivalence permits normalization. Verify generated C++ separately against the pin.

<a id="aud-cat-04"></a>

## AUD-CAT-04 · Medium · Local-only scope leaves the supported build and release path ambiguous

- Requirement/lesson IDs — R3, R5–R7, O1, F01–04, V13, V17, II.15–20, III.30, IV.34.
- File and section — [`README.md:20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/README.md#L20) licensing, [`docs/FEASIBILITY.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L7), [`16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L16) local dependency fallback, [`docs/CURRICULUM.md:67`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L67) II gate, [`docs/VERIFICATION.md:35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L35), [`49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L49) required native checks, [`docs/decisions/README.md:15`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/decisions/README.md#L15) ADR 0009.
- Claim / concern — the fallback combines unresolved semantics and unavailable distribution rights. The draft explicitly requires permission before distribution, but leaves which operations and evidence remain possible under local-only scope unspecified.
- Evidence and reproduction — suppose the owner may test a pin locally while a hosted runner may neither obtain it nor publish linked binaries. A local success cannot satisfy a required hosted native check or authorize a bundled workbench. Conversely, reducing the grammar cannot resolve absent access rights. This is a conditional scenario, not a statement of license terms.
- Impact — required checks may stall, or release planning may count an unreproducible target as supported.
- Proposed resolution — separate denied or unknown access, authorized local verification and permitted distribution. Record allowed actors, acquisition, builds, CI, caches, logs, book excerpts and compiled artifacts per pin. Identify the authorized verification route and releasable evidence. Keep unavailable checks visibly pending and exclude unapproved outputs.
- Measurable closure criterion — F01 and ADR 0009 specify the resulting gate status and artifact list for each case. In a local-only walkthrough the public build needs no restricted source, the native claim requires recorded authorized evidence, and unsupported native distribution remains blocked.

## Review record

Bash 5.2.37(1)-release, Git 2.56.1 and GNU coreutils 9.7. Exact inspection commands below, each group run from `/workspace/scratch/rust-for-audio` after `cd /workspace/scratch/rust-for-audio`. HEAD matched twice. The status checks were empty, the inventory contained 18 Markdown files totaling 610 lines and Git reported no whitespace errors. V01–V16 have no implemented workspace, book, native target or release here. V17 was limited to reviewing the proposed permission and provenance controls. No CI, hardware, build or publication result is claimed.

```sh
git rev-parse HEAD && git ls-files && cat AGENTS.md && cat docs/audits/PROTOCOL.md
date -u +%F && git --version && bash --version && nl --version && git status --short && wc -l $(git ls-files) && for file in docs/audits/FINDING_TEMPLATE.md docs/audits/AUDIT_REGISTER.md docs/VERIFICATION.md docs/decisions/*.md README.md docs/CHARTER.md docs/PR_BODY.md; do echo "$file"; nl -ba "$file"; done
for file in docs/ARCHITECTURE.md docs/FEASIBILITY.md docs/ROADMAP.md docs/CODEX_BOOTSTRAP.md docs/IMPORT.md docs/PEDAGOGY.md docs/STYLE_GUIDE.md; do echo "$file"; nl -ba "$file"; done
nl -ba docs/CURRICULUM.md && git diff --check HEAD && git ls-tree -r --name-only HEAD
git grep -nEi 'catenae|steady|with_block|parallel|workspace|permission' -- README.md docs/ARCHITECTURE.md docs/CURRICULUM.md docs/FEASIBILITY.md docs/VERIFICATION.md && git status --short && git rev-parse HEAD
test -d /workspace/scratch/reports-0d07bcd && echo "Report directory exists" && git diff-tree --check --root -r HEAD && git status --porcelain=v1
```
