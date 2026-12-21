# RFC-0001 · Independent technical editing review

**Verdict — revise.** The proposed pilot can accept lessons whose prerequisites have never been tested with the intended reader. The later release gates can accept working application components without establishing that readers can use those volumes independently. Both are gaps in the draft acceptance criteria. No learner failure or implementation defect has been observed.

## Shared finding fields

- Reviewed commit — `tap/rust-for-audio` PR #1, `0d07bcd23943a9b1df79ee5e43d1faf60e51abf9`. Review date 2026-12-21 UTC from the review host.
- Reviewer/lens — Independent Codex reviewer, lens 7, technical editor.
- Status — Open for all findings. Owner unassigned.
- Disposition / rationale — Pending owner decision. Resolution PR / commit and independent re-review evidence pending.
- Assumptions reviewed — R1 assumes C++/DSP expertise and zero Rust. R6 allows declared prerequisites and a supplied starting snapshot. It does not require four beginner courses. P1–P5, the page ranges and tool choices remain provisional. Detailed lessons can follow the pilot. This review tests whether the proposed gates could detect a broken reader path.
- Limitations — Read all 18 tracked files in a clean checkout. The RFC provides no chapter, exercise, solution, learner session, book build, source crate or released snapshot to assess. Counterexamples below are hypothetical tests of the written rules. No spikes, external source inspection, builds, compiler diagnostics, performance tests or learner trials. V01–V17 implementation and release checks await their artifacts and toolchain pins per [`docs/VERIFICATION.md:37–49`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L37-L49). The local path check below covers part of V16 only.

<a id="aud-edit-01"></a>

## AUD-EDIT-01 · High · Pilot assumes the prerequisite teaching it needs to evaluate

- Requirement/lesson IDs — R1, R2, R8. I.03, I.09, I.10, I.18. M2.
- File and section — [`docs/PEDAGOGY.md:5`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L5), [`32`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L32) (reader contract and pilot), [`docs/CURRICULUM.md:3`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L3), [`11–20`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L11-L20), [`23–30`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L23-L30) (sequence), [`docs/ROADMAP.md:8–9`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L8-L9) (M2–M3).
- Claim / concern — M2 seeks evidence that a Rust newcomer can explain the code and change a stage. It specifies neither the knowledge given to that reader nor a way to distinguish prior instruction from help during review.
- Evidence and reproduction — Walk the M2 selection in order. I.09's buffer move follows I.03 with no I.08 arrays or Vec. I.18's gain and one-pole contract follows I.10 with no I.13 struct or method receivers. The remaining lessons arrive at M3. A reviewer could explain Vec and receivers aloud, accept all four examples and leave the published path untested. The contract permits explicit deferral of small boilerplate, which cannot establish understanding of the exercise's core concept.
- Impact — A pacing approval could reflect the reviewer's coaching. Without a starting knowledge record, a failed task also cannot localize the missing instruction.
- Proposed resolution — Give each pilot a short prerequisite sheet, the minimum preparatory examples or guided bridge, and a starting project. Define one independent prediction or edit per outcome. Record setup help, deferred tokens with lesson IDs, and any hints needed before the learner can proceed. Limit conclusions to the material actually supplied.
- Measurable closure criterion — M2 acceptance requires a prerequisite map and a recorded unassisted attempt after the supplied preparation for each pilot outcome at [`docs/PEDAGOGY.md:32`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L32). Include the attempted answer, observable result and unresolved gaps. Rerun any task requiring an undocumented prerequisite after revising the preparation. Reserve a continuous I.01–I.18 walkthrough for M3.

<a id="aud-edit-02"></a>

## AUD-EDIT-02 · High · Later volumes lack an independent release test

- Requirement/lesson IDs — R6, R3–R5. II.01/20, III.01/30, IV.01/34. M4–M6.
- File and section — [`docs/PEDAGOGY.md:28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L28) (runnable starting snapshots), [`docs/CURRICULUM.md:42`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L42), [`67`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L67), [`71`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L71), [`106`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L106), [`110`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L110), [`147`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L147) (prerequisites and gates), [`docs/ROADMAP.md:9–12`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L9-L12), [`37`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L37) (release gates), [`docs/VERIFICATION.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L7), [`28`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L28) (publication).
- Claim / concern — Independent tags and prerequisite descriptions are promised. Only M3 explicitly checks the book and source release together. M4–M6 do not require a clean start from the volume's own prerequisite snapshot.
- Evidence and reproduction — Consider a Volume IV reader who knows FFI and has the declared background. Give them the tagged book and final compiler demo but omit the compatible starting AST, reference engine and schema fixture from III. An author with an existing workbench could still demonstrate every M6 compiler result. A release tag pointing at finished code alone does not identify the state from which IV.01 begins.
- Impact — Readers may have to reconstruct unpublished intermediate states or finish earlier volumes to start. A green capstone run can miss this failure.
- Proposed resolution — Repeat the book/source check across all volume releases. Identify an immutable starting revision, dependencies, allowed local inputs, fixture, commands, expected result and end state for each. Preserve the local-only Catenae option with precise acquisition prerequisites and a clear boundary on supported claims.
- Measurable closure criterion — Each M3–M6 gate requires a fresh-directory replay on a declared target using only the volume release, its named starting snapshot and documented prerequisites. Record the first runnable result, capstone verification and corresponding HTML/PDF tag. For IV, load a supplied expression and reproduce its reference result before building the compiler. Missing starting data must fail the replay.

<a id="aud-edit-03"></a>

## AUD-EDIT-03 · Medium · A tested solution can leave the exercise untested

- Requirement/lesson IDs — R2, R8. I.09–10, I.18 and subsequent exercises. M2.
- File and section — [`docs/PEDAGOGY.md:16`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L16), [`32`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L32) (exercises and pilot), [`docs/STYLE_GUIDE.md:4`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/STYLE_GUIDE.md#L4), [`11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/STYLE_GUIDE.md#L11) (solution references), [`docs/VERIFICATION.md:7`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L7), [`31`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/VERIFICATION.md#L31) (solution tests and evidence), [`docs/ROADMAP.md:8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L8), [`24–26`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L24-L26) (pilot and layout).
- Claim / concern — Testing the answer and referencing it from the lesson does not test whether the prompt gives the learner enough information to produce a correct answer.
- Evidence and reproduction — Hypothetically, an I.10 transfer task asks for gain while leaving the input's post-call state unspecified. Both returning new storage and mutating the original can produce the same predicted output samples. An in-place solution can pass its numerical tests while the learner has no way to infer which ownership behavior will be assessed. This is a missing prompt check, independent of whether the solution's oracle is correct.
- Impact — A technically valid alternative can appear wrong, or a task can pass without exercising the intended borrowing skill.
- Proposed resolution — Pair each task's prompt, starter, expected observations, solution and checks by ID. Specify constraints observable to the reader, including whether the original buffer must change. Give prediction tasks an explanation rubric and a runnable demonstration. Keep worked reasoning separate until the attempt.
- Measurable closure criterion — At M2, a reviewer using only each prompt and starter can state what counts as success. For every modification and transfer task, apply the same checks to the starter, a plausible wrong answer and the reference solution. Record the intended distinction and verify that it appears in the prompt. In the I.10 example, the check must distinguish a changed original buffer from an unchanged one.

<a id="aud-edit-04"></a>

## AUD-EDIT-04 · Medium · Uniform lesson requirements invite irrelevant failure demonstrations

- Requirement/lesson IDs — R1, R2, R8. I.01, III.11, IV.30. M2.
- File and section — [`docs/PEDAGOGY.md:7–18`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L7-L18) (lesson sequence), [`docs/CURRICULUM.md:11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L11), [`85`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L85), [`143`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L143) (outcomes), [`docs/ROADMAP.md:14`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L14), [`50`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L50) (scope), [`docs/STYLE_GUIDE.md:7–8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/STYLE_GUIDE.md#L7-L8) (evidence classes).
- Claim / concern — The sequence requests a C++ comparison, a verified compiler error and a listening or measurement activity in each lesson without specifying applicability. Several outcomes have no meaningful compiler failure.
- Evidence and reproduction — A keyboard-inaccessible editor in III.11 can compile successfully. A crossfade that exceeds available headroom in IV.30 can also compile. Adding an unrelated syntax error to either would satisfy step 5 without illustrating the learner's likely mistake. I.01 asks only for installation and a project.
- Impact — Literal compliance consumes lesson space and testing effort. Selective compliance without a rule leaves reviewers using different acceptance standards. No specific page overrun is asserted.
- Proposed resolution — Keep a shared outcome, reproducible setup, observable check, exercise and readiness test. Select the failure demonstration by outcome. Use a verified diagnostic for a type error, a keyboard operation with a documented focus result for accessibility, or a measured peak against a declared limit for a transition. Allow a short rationale when a C++ comparison adds no learning value. Retain the distinction between predicted, illustrative and captured results.
- Measurable closure criterion — The template states applicability and evidence type. Apply it to one pilot Rust lesson and outline I.01, III.11 and IV.30. Each has a relevant success and failure observation. Any claimed compiler output still requires a verified fixture. No unrelated error is necessary to pass editorial review.

<a id="aud-edit-05"></a>

## AUD-EDIT-05 · Medium · The frontend learning risk has no matching pilot

- Requirement/lesson IDs — R1, R4, R8. III.01–03, III.08. F07, M5.
- File and section — [`docs/ROADMAP.md:8`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L8), [`11`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L11), [`48`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/ROADMAP.md#L48) (pilot, frontend milestone and risk), [`docs/FEASIBILITY.md:13`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/FEASIBILITY.md#L13) (F07), [`docs/CURRICULUM.md:71`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L71), [`75–77`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L75-L77), [`82`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/CURRICULUM.md#L82) (Volume III entry), [`docs/PEDAGOGY.md:32`](https://github.com/tap/rust-for-audio/blob/0d07bcd23943a9b1df79ee5e43d1faf60e51abf9/docs/PEDAGOGY.md#L32) (pilot evaluation).
- Claim / concern — The risk register assigns learner overload to F07 and the pilot. Neither asks a reader without web experience to complete a frontend task.
- Evidence and reproduction — F07 can pass with a responsive prototype built by a web specialist. The named pilot covers only Volume I. III.02 then combines asynchronous messaging and serialization after one shell lesson. A prepared project could hide how an input reaches Rust, even if the reader can launch it. The measured prototype provides no evidence about that learning step.
- Impact — The first evidence that the bridge from Rust to frontend development is insufficient could arrive after substantial editor material has been authored.
- Proposed resolution — Add a small reader trial before scaling M5. Use the selected frontend stack and an existing starter. Cover only the tools, event handling, serialization and error handling needed to complete the first parameter change. Keep the F07 timing evidence separate.
- Measurable closure criterion — Update the risk register to name the trial and milestone. Record a reader with the declared Rust prerequisites and no web background starting the shell, tracing a frequency edit through the boundary, predicting rejection of an invalid value and making a second control change without undocumented setup. Record interventions, revise the bridge and retest blocked steps.

## Reproduction record

The following read-only commands ran from `/workspace/scratch/rust-for-audio` after `cd /workspace/scratch/rust-for-audio`. Git 2.56.1, GNU Bash 5.2.37(1)-release, GNU coreutils 9.7, Python 3.12.14. All completed successfully. HEAD matched the requested commit. Both status checks and the worktree whitespace check produced no output. The latter checks local differences only. The 18 files contained 610 lines. The 11 inline Markdown link destinations existed. All 110 lesson IDs were unique and consecutive within volumes, with counts 26, 20, 30 and 34. These checks do not establish prerequisite completeness.

```bash
git rev-parse HEAD && git ls-files && git status --short && cat AGENTS.md docs/audits/PROTOCOL.md && date -u && git --version && bash --version
wc -l $(git ls-files) && for f in README.md docs/{CHARTER,PEDAGOGY,STYLE_GUIDE,VERIFICATION}.md docs/audits/{AUDIT_REGISTER,FINDING_TEMPLATE}.md; do echo "$f"; nl -ba "$f"; done
for f in docs/{CURRICULUM,ROADMAP,FEASIBILITY}.md; do echo "$f"; nl -ba "$f"; done
for f in docs/{ARCHITECTURE,CODEX_BOOTSTRAP,IMPORT,PR_BODY}.md docs/decisions/{README,TEMPLATE}.md; do echo "$f"; nl -ba "$f"; done && nl --version && date --version && wc --version && cat --version
python3 --version && python3 - <<'PY'
from pathlib import Path
import re
files = list(Path('.').rglob('*.md'))
links = [(f, p) for f in files for p in re.findall(r'\]\(([^)]+)\)',f.read_text())]
print(len(files),len(links),[(f,p) for f,p in links if not (f.parent / p).exists()])
s = Path('docs/CURRICULUM.md').read_text()
ids = re.findall(r'^\| ([IV]+\.\d+) \|',s,re.M)
print(len(ids),len(set(ids)))
for v in ('I','II','III','IV'):
    rows = [i for i in ids if i.startswith(v+'.')]
    print(v,len(rows),rows == [f'{v}.{i:02}' for i in range(1,len(rows)+1)])
PY
git diff --check HEAD && git status --short
```
