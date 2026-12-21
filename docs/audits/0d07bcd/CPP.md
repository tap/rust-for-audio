# RFC-0001 adversarial review · C++ newcomer

**Verdict — revise.** The planned pilot cannot yet distinguish a gap in the lesson from a gap in the learner's preparation. Give a first-time Rust reader a complete route through the pilot before using it to accept pacing.

## Review record shared by every finding

- Reviewed commit: `tap/rust-for-audio` PR #1, `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`, 2026-12-21 UTC.
- Reviewer/lens: independent agent, lens 2, experienced C++ audio engineer new to Rust and Cargo. This is a document walkthrough. No human learner results are claimed.
- Status: open for all findings.
- Owner: unassigned.
- Disposition / rationale: pending owner adjudication.
- Resolution PR / commit: none.
- Independent re-review evidence: none.
- Assumptions reviewed: C++ templates, RAII, DSP and concurrency are familiar. Rust, Cargo, web tooling and compiler construction are unfamiliar. I followed the listed order and allowed the local explanations and explicit small deferrals in [`docs/PEDAGOGY.md:5`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L5). I allowed the baselines promised at line 28. I did not assume unpublished supporting lessons, proposed stack choices, executable examples or approved dependency access.
- Limitations: the 18 tracked files are all Markdown. The missing scaffold is planned at M1 ([`docs/ROADMAP.md:16-35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L16-L35)). V01–V17 were not executed. No pinned build, chapter, code fixture, release, dependency set, CI configuration or hardware target exists here to exercise the proposed checks ([`docs/VERIFICATION.md:9-29`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L9-L29), [`37-49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L37-L49)). No spikes, external source checks, API tests or measured learner outcomes. Counterexamples are reasoning exercises. Where the plan permits multiple implementations I identify the risk conditionally.

### Reproduction record

All checkout commands ran from `/workspace/scratch/rust-for-audio` using Bash 5.2.37(1)-release on x86_64 Linux, Git 2.56.1 and GNU coreutils 9.7. Each command group below was prefixed with `cd /workspace/scratch/rust-for-audio &&`.

```bash
git rev-parse HEAD && git ls-files && cat AGENTS.md docs/audits/PROTOCOL.md && git --version && date -u
wc -l $(git ls-files) && for file in README.md docs/{CHARTER,CURRICULUM,PEDAGOGY}.md; do echo "$file"; nl -ba "$file"; done
for file in docs/{ARCHITECTURE,CODEX_BOOTSTRAP,FEASIBILITY,IMPORT,PR_BODY,ROADMAP,STYLE_GUIDE,VERIFICATION}.md docs/audits/{AUDIT_REGISTER,FINDING_TEMPLATE}.md docs/decisions/{README,TEMPLATE}.md; do echo "$file"; nl -ba "$file"; done
git --no-optional-locks status --short && git diff HEAD^ HEAD --check && git ls-files | wc -l && bash --version && nl --version && cat --version && wc --version && date --version && ls -ld /workspace/scratch/reports-0d07bcd
nl -ba AGENTS.md && nl -ba docs/audits/PROTOCOL.md && git rev-parse HEAD^ && git ls-tree -r --name-only HEAD
```

All completed successfully. HEAD matched the requested SHA, parent `0c8fcaf8a1cf728a06443dc10960ec3fd2240503`. Clean short status, no diff whitespace diagnostics, 18 tracked paths, 610 lines read including the protocol and templates. I traced each lab to earlier concepts, attempted to locate the starting file, command and independent check, and compared omissions with the proposed milestone exits.

<a id="aud-cpp-01"></a>

## AUD-CPP-01 · High · Pilot assumes lessons scheduled after the pilot

- Severity: High
- Requirement/lesson IDs: R1, R2, R8 · I.03, I.09–10, I.18 · M1–M3.
- File and section: [`docs/ROADMAP.md:7-9`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L7-L9) milestone exits, [`docs/PEDAGOGY.md:30-32`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L30-L32) pilot, [`docs/CURRICULUM.md:3`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L3), [`11-28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L11-L28) dependencies, [`docs/CHARTER.md:40-42`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CHARTER.md#L40-L42) success.
- Claim / concern: M2 asks reviewers to accept pacing on isolated lessons. M3 supplies the missing foundations. M1 proves publishing infrastructure, with no requirement to bridge these gaps.
- Evidence and reproduction: start M2 with an empty editor. I.03 expects installation and project creation from I.01–02. Between I.03 and I.09 the reader misses bindings, function signatures, indexing and Vec. Jumping from I.10 to I.18 omits slices, struct fields, receivers and method definitions in I.11–13. A starter crate containing a working one-pole filter can still leave a newcomer unable to explain which receiver can update its state. The pilot asks for that kind of independent modification.
- Impact: review can pass through copying working code or fail because the reviewer lacks prerequisites. Neither observation isolates the quality of the planned instruction.
- Proposed resolution: add a compact, tested prerequisite path to M2, including setup, a bridge before each jump and a short readiness task. Distinguish evidence for isolated lessons from evidence for the complete sequence. Repeat the connected walkthrough when M3 fills in the gaps.
- Measurable closure criterion: specify each pilot entry state, required concepts, supplied materials and individual tasks in M2. At that gate, record a fresh C++ learner creating and running the project, predicting a move error, choosing a valid signature for the buffer type taught so far and modifying the filter. Record any assistance or unexplained tokens and retest unresolved gaps.
- Limitations: the sequence gap is observable now. Its effect on learners remains unmeasured.

<a id="aud-cpp-02"></a>

## AUD-CPP-02 · Medium · Early labs depend on unnamed Rust features

- Severity: Medium
- Requirement/lesson IDs: R1, R2 · I.01–08, I.12–17, I.25.
- File and section: [`docs/CURRICULUM.md:11-27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L11-L27), [`35`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L35) opening labs, [`docs/PEDAGOGY.md:9-18`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L9-L18), [`20-24`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L20-L24) lesson sequence and WAV setup, [`docs/STYLE_GUIDE.md:4-7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/STYLE_GUIDE.md#L4-L7) lesson metadata.
- Claim / concern: the plan asks for a measurable result, intentional failure and independent modification from the outset. It does not distinguish when readers first run supplied machinery from when they must understand or write it.
- Evidence and reproduction: trace the following plausible tasks. These are conditional examples, since no implementation is chosen.
  - I.01 creates a project before I.02 covers Cargo. I.02 runs a sample before I.03 explains the generated entry point. I.03's sine can be one formatted value, but naming a phase, typing a literal, calling a method or looping draws on I.04, I.05, I.13 or I.07. Even the entry point uses function syntax formalized at I.06.
  - I.05's checked conversion can produce a Result before I.14–15 explain matching and propagation. A C++ reader cannot infer what to do on overflow from the cast example.
  - I.07's early WAV writer may need dependency setup, configuration construction, a mutable method receiver, error handling and finalization before I.09–10 and I.13–15. A visible API name alone gives no recovery path for a bad output directory.
  - An I.08 Vec example can involve generics, method calls and implicit borrowing. A named borrowed view in I.12 could need a struct declaration from I.13. An I.17 iterator chain can require the associated type and generic notation of I.18–20. Writing a unit test with attributes before I.25 has the same issue even though I.02 teaches running tests.
- Impact: a reader who can compute the sample may be unable to change the duration, diagnose an output failure or check the result without copying unexplained Rust.
- Proposed resolution: annotate each first use as explained here, supplied with a named revisit, or deferred. Start with one terminal sample. Provide a tested WAV helper with an explicit input contract, output path and failure behavior, then reopen it when errors are taught. Use a borrowed slice return before named view types and separate running tests from authoring tests.
- Measurable closure criterion: require an early lesson dependency table with no unmapped first use. At pilot or chapter review, have a newcomer vary gain and duration, check frame count and peak without playback, and identify a controlled output error using only material available by I.07. Verify the I.05 overflow and I.17 consumption exercises likewise at their scheduled points.
- Limitations: the RFC already permits local explanations. These are gaps in the handoff to lesson authors, not evidence of defective source.

<a id="aud-cpp-03"></a>

## AUD-CPP-03 · Medium · The move analogy predicts the wrong operations

- Severity: Medium
- Requirement/lesson IDs: R1 · I.09–10, I.13, I.16–17.
- File and section: [`docs/PEDAGOGY.md:12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L12), [`24`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L24) C++ bridge and ownership progression, [`docs/CURRICULUM.md:19-20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L19-L20), [`23`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L23), [`26-27`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L26-L27) move and capture labs.
- Claim / concern: “C++ move leaves a usable moved-from object” conflates applying a cast, selecting an operation and satisfying that object's later operation preconditions. The Rust half leaves the reader to guess whether passing a sample, a buffer or one field moves the whole variable.
- Evidence and reproduction: reason through a nonempty C++ vector. Applying std::move alone transfers no storage. After move construction a reader cannot assume element zero is present. For a user-defined owner that clears its pointer, a method requiring a non-null pointer has lost its precondition. In Rust, copying an f32 leaves the source readable, moving a Vec by value prevents reading that value, and reinitializing a mutable binding can make it usable again. Moving one non-Copy field of a suitable plain struct can leave another field readable.
- Impact: the analogy can teach a reader to predict consumption from spelling alone and to clone unnecessarily before passing a buffer.
- Proposed resolution: distinguish cast, actual move, type-specific postconditions and Rust place initialization. Contrast taking ownership, borrowing and copying with the same gain task. Return to partial moves once structs are taught.
- Measurable closure criterion: correct the rule in the RFC. Require pilot predictions and later verified examples for cast alone, actual transfer with a guarded C++ read, Rust Copy, moved read, reinitialization and borrowing. Include the disjoint-field case at I.13. No example should perform an invalid C++ access.
- Limitations: language-level counterexamples only. The eventual fixtures require pinned compilers and primary references.

<a id="aud-cpp-04"></a>

## AUD-CPP-04 · Medium · A workspace test can pass without the learner's edit

- Severity: Medium
- Requirement/lesson IDs: R2, R6 · I.01–03, I.09–10, I.18, I.24–26 and all volume entry points · F08, V04–06.
- File and section: [`docs/ROADMAP.md:16-34`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L16-L34) file layout, [`docs/VERIFICATION.md:13-18`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L13-L18), [`37-49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L37-L49) commands, [`docs/PEDAGOGY.md:10`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L10), [`16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L16), [`28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L28) independent work, [`docs/FEASIBILITY.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L14) publishing pilot.
- Claim / concern: the RFC promises exact commands and snapshots. Its infrastructure acceptance can still check the maintained example and solution while never running the learner's modified starter.
- Evidence and reproduction: choose the permitted independent crate option at [`docs/ROADMAP.md:24`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L24). Create a project elsewhere as I.01 requests. Running the root workspace test from the checkout then tests no files in that separate project. Conversely, a workspace with several binaries needs an unambiguous run target. The proposed commands never select a learner program, deliberate failure, corrected program or solution. The layout does not say which manifest, lockfile and target each one uses.
- Impact: a learner can change the wrong file and see green tests or fail to reproduce the exercise after disconnecting from the network.
- Proposed resolution: have F08/M1 rehearse one complete learner path. Require a starting tag or creation command, platform, working directory, manifest, dependency preparation, editable file, run target, failure fixture, correction, check command, output location and separate solution path. Map standalone crates to explicit checks. Repeat at each volume entry.
- Measurable closure criterion: after dependency setup, replay the printed steps offline on a clean supported machine. Changing only the starter's gain to an incorrect value must fail the named numeric check even with a correct solution present. Restore the gain, verify the result and separately reproduce and correct the intended compiler error.
- Limitations: conditional on project layout. No commands are asserted to work against a future workspace.

<a id="aud-cpp-05"></a>

## AUD-CPP-05 · Medium · The first mixed-language build lacks a taught route

- Severity: Medium
- Requirement/lesson IDs: R1, R3, R6 · II.09–16, IV.13 · F02.
- File and section: [`docs/CURRICULUM.md:54-61`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L54-L61), [`126`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L126) systems lessons, [`docs/FEASIBILITY.md:8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L8) bridge proof, [`docs/VERIFICATION.md:49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L49) native prerequisites.
- Claim / concern: familiarity with a C++ toolchain does not teach Cargo how to build or find a C++ library. The sequence gives no explicit learning outcome for the transition from Rust-only tests to linking and running a native caller and a Rust caller.
- Evidence and reproduction: follow II.14–15 with a working C++ library and a Rust declaration. A Rust type check can leave the native symbol unresolved until final linkage. The reader has no assigned step for choosing a native artifact, matching target and runtime, supplying search paths, rebuilding after a header edit or locating a shared library at launch. Earlier II.10 ring buffers, II.12 SIMD and II.13 embedded work may also assume unsafe operations, target configuration or linking before II.14, depending on implementation.
- Impact: a passing author-side F02 build may leave readers unable to isolate a build, link, load or contract failure independently.
- Proposed resolution: label the safe interface and supplied internals of the earlier labs. Introduce the selected build mechanism, target configuration, linkage and error categories on the II.14 toy before adding Catenae. Reuse that recipe in II.15 and IV.13.
- Measurable closure criterion: require a clean supported-target build and both caller tests from documented files and commands. Omit a required native dependency in a controlled fixture, identify the failing phase, restore it and demonstrate that a changed native implementation reaches the Rust test. Record which earlier labs require supplied support.
- Limitations: no particular build tool, linker message or Catenae distribution permission is presumed.

<a id="aud-cpp-06"></a>

## AUD-CPP-06 · Medium · Editor and compiler exercises borrow later instruction

- Severity: Medium
- Requirement/lesson IDs: R4, R5, R6 · III.01–03, III.08–10, III.16–20, IV.02–06, IV.13–17, IV.21–23, IV.27–30.
- File and section: [`docs/CURRICULUM.md:71-84`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L71-L84), [`90-94`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L90-L94), [`106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L106), [`110-119`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L110-L119), [`126-136`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L126-L136), [`140-143`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L140-L143), [`149`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L149) prerequisites and labs, [`docs/ARCHITECTURE.md:50-58`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ARCHITECTURE.md#L50-L58) backend paths, [`docs/ROADMAP.md:48`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L48) frontend risk.
- Claim / concern: the curriculum leaves several boundaries between supplied infrastructure and learner implementation undecided. Its only specified learner pilot covers Volume I.
- Evidence and reproduction: ask a reader with exactly the listed prerequisites to perform these tasks.
  - Change frequency in III.02. The reader needs an event, request, response and error path. III.01 compresses web basics and the host into one shell. Event handling and Serde appear explicitly in III.10 and III.08. No prior Rust lesson explicitly covers futures or await if the chosen command uses them.
  - Import malformed DSL text in III.17 and keep the current plan active in III.20. Lexing and parsing are assigned to IV.03, and the detailed retirement and transition lessons to IV.27–30. II.10 covers bounded messages, which alone do not explain when an old plan can be destroyed.
  - Run the gain differential test in IV.14. The reader needs a way to call the compiled function before ORC in IV.21 and the kernel ABI in IV.23. An offline harness is possible, but the sequence leaves its entry contract and availability implicit. Direct lowering remains optional.
- Impact: the independent Volume III capstone risks requiring Volume IV. Readers may treat an unexplained harness as the required native path or assume the optional backend must be built first.
- Proposed resolution: name the minimal event and serialization path in III.01–02, then deepen it later. Specify the parser subset or supplied parser, reference plan ownership and failure behavior in III. Declare the IV.14 offline harness and minimal callable contract, distinguishing it from later live publication. Add a reader walkthrough to each affected milestone.
- Measurable closure criterion: from the Volume III baseline alone, demonstrate a valid and rejected control edit, round-trip text, reject malformed input and retain a working reference plan with no IV build or reading. From IV.13 prerequisites, run IV.14's comparison and identify the call contract without an optional lowering implementation. Record every prerequisite or supplied file used in both walkthroughs.
- Limitations: these are sequencing risks. Authors could teach smaller versions locally. No claim about the correctness of a future parser, UI or JIT is made.
