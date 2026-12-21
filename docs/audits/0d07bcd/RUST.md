# RFC-0001 · Independent Rust specialist review

**Verdict — revise.** The foreign ownership handoff needs a testable safety gate. The move comparison and lesson dependencies also need correction before the pilot. No implementation defect is asserted against this documentation-only PR.

## Review record

These fields apply to each finding below. Severity appears in each heading.

- Reviewed commit: `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`, tap/rust-for-audio PR #1, 2026-12-21 UTC.
- Reviewer/lens: Independent Rust specialist, protocol lens 1.
- Status: open
- Owner: unassigned
- Disposition / rationale: pending owner adjudication
- Resolution PR / commit: none
- Independent re-review evidence: none
- Limitations: Read all 18 tracked files. Reviewed the proposed plan, with O2, O3 and ADRs still pending. No pinned compiler, manifests, manuscript, native sources or runnable fixtures in the checkout. All counterexamples below are reasoning examples. No compiler output, external API confirmation, feasibility results or runtime measurements are claimed.

Assumptions reviewed include zero Rust background, the proposed stable 2024 edition, C++ familiarity, borrowed audio buffers, static and dynamic stage dispatch, an optional embedded target, native thread transfer, and intentional compiler errors. The provisional language choice does not establish any dependency's behavior.

<a id="aud-rust-01"></a>

## AUD-RUST-01 · High · Prove thread transfer of the actual foreign owner

- Requirement/lesson IDs: R3, R5, R8 · II.09, II.15–16, II.20, IV.27 · F02, F05, V09–10.
- File and section: [`docs/ARCHITECTURE.md:46`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L46), [`52`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L52), [`58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L58) (runtime, backends, live changes), [`docs/FEASIBILITY.md:8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L8), [`11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L11), [`16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L16) (F02/F05), [`docs/CURRICULUM.md:54`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L54), [`61`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L61) (thread contract).
- Claim / concern: The design requires a proof before unsafe Send/Sync implementations. The two acceptance tests can succeed separately without proving that the actual prepared foreign state may cross the required threads.
- Evidence and reproduction (hypothesis): Consider a handle valid only on its creating thread. F02 can run both callers on one thread. F05 expressly permits a freely transferable toy. Both can pass while preparing the real handle on a worker, processing on audio and destroying on a different worker violates its contract. A raw pointer field inhibits automatic Send, but an integer handle can acquire Send and Sync automatically even with the same foreign restriction. Exclusive handoff requires transferability. Sharing references has a separate proof obligation.
- Impact: A real backend can fail to type-check at integration or expose safe callers to foreign memory misuse despite an apparently green spike record.
- Proposed resolution: Link F02 and F05 before enabling the threaded native path. Record creator, permitted process and destruction threads, retained buffer lifetimes, exclusive access and shutdown rules for each owner. Check inferred as well as manual auto traits. Keep thread-affine handles confined and scope out unsupported handoffs.
- Measurable closure criterion: The RFC names the gate and fallback. Before a threaded claim, require pinned foreign evidence and independent review for each allowed transition, positive/negative Rust trait fixtures for the chosen owner and a real-handle prepare/process/retire/shutdown trace including cancellation. An unsupported transition must be rejected or unreachable. A toy result alone cannot clear this gate.
- Limitations: No claim about actual Catenae affinity. Its contract remains open.

<a id="aud-rust-02"></a>

## AUD-RUST-02 · Medium · Narrow the C++ and Rust move comparison

- Requirement/lesson IDs: R1, R2 · I.09–10, I.13, M2.
- File and section: [`docs/PEDAGOGY.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L12) (lesson sequence, step 4), [`docs/CURRICULUM.md:19–20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L19-L20) (ownership and borrows).
- Claim / concern: The prescribed comparison says “C++ move leaves a usable moved-from object” without defining permissible uses or distinguishing a cast from a transfer. The Rust side omits which place becomes uninitialized.
- Evidence and reproduction (observed wording, semantic counterexamples): Applying std::move alone to a buffer need not transfer anything. After move construction of a unique_ptr, dereferencing the emptied source is invalid. In Rust, moving a Vec field from a struct without Drop still permits reading an untouched sibling field. A mutable binding can be reinitialized after a move. Reading a Copy sample by value leaves its source initialized.
- Impact: A learner can predict both an invalid C++ use and a false Rust rejection from the prescribed rule.
- Proposed resolution: Separate cast, selected operation and type-specific postconditions. Teach the moved Rust place, Copy and reinitialization at I.09. Return to partial moves and Drop restrictions after fields at I.13. Keep the existing lifetime warning and distinguish a borrow from transfer.
- Measurable closure criterion: Replace the universal comparison. The pilot checks predictions for C++ cast versus move construction, Rust Copy, use after moving a buffer, and valid reassignment. Require a subsequent passing sibling-field case with a failing whole-value use and verified explanation.

<a id="aud-rust-03"></a>

## AUD-RUST-03 · Medium · Reconcile iterator Item with the prescribed trait sequence

- Requirement/lesson IDs: R1, R2 · I.16–20, M2.
- File and section: [`docs/PEDAGOGY.md:5`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L5), [`24`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L24) (reader contract, example progression), [`docs/CURRICULUM.md:26–30`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L26-L30) (closures through associated types).
- Claim / concern: The progression requires a concrete implementation and generic caller before associated types, yet I.17 names Iterator, IntoIterator and Item before I.18–19 teach those prerequisites.
- Evidence and reproduction (observed ordering): Item is itself an associated type. An RMS helper constrained by an iterator whose Item is f32 would already rely on a bound and associated-type equality. Borrowed iteration over a Vec of samples yields references, whereas consuming it yields values. Treating both as “samples” hides the ownership difference.
- Impact: The first iterator lab has two incompatible interpretations of how much type machinery it may assume.
- Proposed resolution: Explicitly permit a concrete preview in I.17. Trace sample value, shared reference and exclusive reference for the three iteration modes, including when the source can be reused. Defer generic signatures and associated-type equality to I.20 and revisit that lab there.
- Measurable closure criterion: Both documents specify the same preview boundary. The I.17 exercise asks readers to predict element types and source usability in all three cases without needing generic bounds. I.20 checks a correctly constrained helper and a mismatched item type.

<a id="aud-rust-04"></a>

## AUD-RUST-04 · Medium · Verify the embedded feature set independently

- Requirement/lesson IDs: R1, R6, R8 · I.24, II.13 · V02–04, ADR 0002.
- File and section: [`docs/CURRICULUM.md:34`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L34), [`58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L58) (features and embedded target), [`docs/VERIFICATION.md:14–16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L14-L16), [`41–49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L41-L49) (candidate matrix), [`docs/ROADMAP.md:27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L27) (shared crates).
- Claim / concern: The feature matrix is deferred and names native hosts. No gate connects the fixed-storage exercise to an isolated build for a target without std, or teaches the cfg distinction that build requires.
- Evidence and reproduction (hypothesis): Suppose a host member enables the DSP dependency's std feature and the embedded consumer disables defaults. A combined build for the same host target can unify the dependency's features, masking an accidental std import. Cargo's all-targets option selects kinds of Cargo targets such as examples and tests. It does not cross-compile for the embedded target. A no_std crate can also depend on allocation.
- Impact: The host checks could pass while II.13 cannot build or depends on an allocator absent from the exercise.
- Proposed resolution: Teach conditional compilation, additive features and default features at I.24. Bring a separate minimal consumer and a target triple into O2 or narrow II.13 explicitly. Distinguish a library type-check from a linked fixed-storage demonstration.
- Measurable closure criterion: Record the package, exact target, flags, feature graph and pinned toolchain. Verify an isolated minimal build and a separate host build. Introducing a std-only dependency must fail the embedded check. Require a linked consumer without an allocator before claiming allocator independence.
- Limitations: No feature graph exists yet. This is a proposed gate for the retained exercise.

<a id="aud-rust-05"></a>

## AUD-RUST-05 · Medium · Bind expected errors to the teaching site

- Requirement/lesson IDs: R1, R2, R8 · I.09–10, I.12 · F08, V05–06.
- File and section: [`docs/VERIFICATION.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L7), [`18`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L18) (source-to-book, V06), [`docs/PEDAGOGY.md:13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L13) (intentional failure), [`docs/FEASIBILITY.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L14) (pilot).
- Claim / concern: The policy correctly requires intended-cause evidence but permits diagnostic-ID assertions without a site check or a passing repair of the same fixture.
- Evidence and reproduction (hypothesis): Remove the final use of the first mutable borrow in the teaching example. Its borrow may end before the second borrow. Leave a separate overlapping pair in setup. The file still fails for the same category and an ID-presence check can pass while the displayed example is now legal. No missing import is involved.
- Impact: The publication pipeline could teach lexical scope as the duration of every borrow and certify an obsolete failure.
- Proposed resolution: Match the primary diagnostic to the intended source anchor and conflicting uses, reject unrelated primary failures, and compile a minimally corrected twin with identical edition, dependencies and flags. A reviewed span-bearing snapshot can satisfy the location requirement.
- Measurable closure criterion: F08 includes a negative control where only setup has the same error. The checker rejects that control, accepts the intended failure, and requires the repaired twin to compile. Preserve all three outcomes with the pinned toolchain.

## Checks and reproducibility

Bash 5.2.37(1)-release, Git 2.56.1, GNU coreutils 9.7. The following read-only commands cover the inspection. The final HEAD and porcelain checks gave the same commit and an empty working-tree report. The diff check covered local drift only. The inventory contained 18 tracked Markdown files. No rustc, cargo or mdbook executable resolved on PATH.

```bash
cd /workspace/scratch/rust-for-audio
git rev-parse HEAD && git ls-files && cat AGENTS.md docs/audits/PROTOCOL.md && wc -l $(git ls-files)
for f in README.md docs/{CHARTER,ARCHITECTURE,VERIFICATION}.md docs/audits/{AUDIT_REGISTER,FINDING_TEMPLATE}.md docs/decisions/*.md;do echo "$f"; nl -ba "$f";done
nl -ba docs/CURRICULUM.md
for f in docs/{CODEX_BOOTSTRAP,FEASIBILITY,IMPORT,PEDAGOGY,PR_BODY,ROADMAP,STYLE_GUIDE}.md;do echo "$f";nl -ba "$f";done
git --version; bash --version; nl --version; cat --version; date -u
git --no-optional-locks status --short --branch
git diff --check HEAD
git ls-files | wc -l
command -v rustc cargo mdbook
nl -ba AGENTS.md; nl -ba docs/audits/PROTOCOL.md
git rev-parse HEAD; git --no-optional-locks status --porcelain=v1
git grep -nE 'Send|Sync|thread|no_std|cfg|compile.fail|moved-from|associated types|Iterator' -- AGENTS.md docs/{ARCHITECTURE,CURRICULUM,FEASIBILITY,PEDAGOGY,VERIFICATION}.md
```

V01–V17 were not executed. The candidate commands are conditional on scaffolding and installation ([`docs/VERIFICATION.md:37–49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L37-L49)). There are no source projects, native dependencies, build workflows, book artifacts or supported targets here to validate. No spikes, external writes, source edits, or owner dispositions were performed.
