# Rust & Sound · Facilitator guide

**Keep separate from the reader packet.** Book cf40c1d, I.01–26.
The trial tests whether experienced C++ audio DSP engineers new to Rust
can learn from the draft and complete one project without coaching.

## Recruit and prepare

Invite readers privately. Explain what you want to learn, agree on
what anonymous notes may be retained and for how long, and allow
withdrawal. Do not collect identities, device IDs, private paths, raw
logs or source submissions. Keep completed records outside version
control and off public issues. Prefer a first-time reader. Record
previous pilot or Rust exposure separately from fresh-reader evidence.

Start with x86-64 Linux and Bash where possible. Track macOS and Windows
via WSL as separate exploratory runs. Record architecture and tool
versions. Earlier short pilot reports do not cover the full book or
native Windows. Do not pool these results.

Give out only the reader packet. Use a fresh extraction per attempt.
Ask the reader to work in order and use one project even if this takes
several sittings. Reserve a separate setup session if useful. Set no
time limit. An opening script follows.

> We are testing the book. Please say what you expect before you run
> a command and explain any surprises. Work at your own pace. You can
> stop, take a break or skip a question. I will record where the text
> leaves you guessing. Please keep any identifying information private.

Record the preflight result and setup help separately. If it fails,
stop and resolve the setup issue before testing instruction. The packet
uses a durable practice directory instead of the book's temporary one.
The preflight ends with a reference to the earlier pilot. Return to I.01.

## Observe without steering

Use a private copy of `Scores.csv`. Record each first prediction, edit,
explanation and observed result in the reader's own words or refer to
the corresponding anonymous record. Use relative filenames and lesson
IDs. Ask neutral questions such as “What did you expect?” and “Which
sentence did you use?” Avoid suggesting a fix. Record interruptions,
unfamiliar terms, the first unclear step and active minutes.

Use the book, assigned references, compiler and printed checks. For
expected failures ask which operation caused the diagnostic and how
the reader confirmed the repair. When a check passes, ask to see the
reader's change locally. A matching printed number can hide a wrong
algorithm. Do not run untrusted submissions on your machine.

## Score and retest

Use one of these outcomes per entry. A blank means unreached.

- **Independent pass** — correct prediction or diagnosis with a reason,
  requested edit or action, and confirming observation without help.
  A deliberate lesson failure followed by the intended recovery counts.
- **Incorrect** — mistaken prediction, explanation or implementation.
  Preserve the first result and note any later self-correction.
- **Assisted** — used a hint, solution, AI completion or outside help
  for the task. Record what changed and when. Setup help stays separate.
- **Blocked** — could not continue. Identify the earliest obstacle and
  whether it concerns the environment, text or exercise.

Pause before providing help. If the reader elects to continue after
a rescue, identify later results dependent on it. Retain the original
row and record any retry in a new round, with the prior code and ID.
After revision retest each non-pass from the last independently reached
state in a fresh copy. Record prior exposure. Obtain a fresh independent
continuous run before counting a broken sequence as complete.

## Evidence by lesson

These are minimum checks alongside the printed task, including its
transfer questions. Use the worked notes in `foundations/answers` only
after the attempt. For I.01 and I.02 there is no lettered task.

| Lesson | Task | Look for |
|---|---|---|
| I.01 | - | From an empty directory, selects Rust 1.88.0 and creates one edition 2024 binary package offline. |
| I.02 | - | Locates the manifest and source, predicts the greeting, interprets zero tests and recovers from selecting the wrong target. |
| I.03 | S | Explains the sine expression and predicts 0.500000 from the changed multiplier. Reject a hard-coded result. |
| I.04 | G | Diagnoses the immutable assignment and explains the scoped gains. Dry 0.25, probe −0.03125 and wet 0.0625 agree in both profiles. |
| I.05 | U | Distinguishes checked failure at 32,768 from the signed cast to −32,768. Explains 880 Hz without shifting the reference note. |
| I.06 | W | Repairs the semicolon error. Explains the odd function and −0.125 result. |
| I.07 | T | Demonstrates the missing directory and recovery. Verifies both 960-frame files, peak 2,048 counts and gated endpoint without overwriting the first render. |
| I.08 | B | Explains length vs capacity and the failed access. Retains five values with first absolute peak at index 1. |
| I.09 | O | Explains Copy, move, reinitialization and independent clone. Only the monitor starts at 0.03125. Distinguishes a C++ cast from move construction. |
| I.10 | L | Identifies overlapping uses and ends the shared read before the edit. Changes original storage to 0.25 and −0.125, handles an empty buffer. |
| I.11 | P | Distinguishes interleaved frames from planes. Only the right plane goes silent. An odd input leaves the result intact. |
| I.12 | F | Rejects a local reference. Uses the returned second frame of the program after the cue expires. Explains lifetime limits. |
| I.13 | Q | Explains partial move and continuation. Split and whole renders have the same four samples and final phase, including empty tail. |
| I.14 | N | Repairs the missing match arm, preserves silence and ignores a different key’s note-off. Explains consecutive note-ons. |
| I.15 | R | Separates new, existing and other errors. Both original WAVs still verify. Explains the file length checks. |
| I.16 | E | Explains capture and reborrowing. Alternates gain across the split, matching the whole run and advancing once per frame. |
| I.17 | M | Diagnoses and repairs E0382 after consumption. Explains shared, exclusive and consuming iteration. Counts one visit per frame, defers work until consumption and obtains a silent mix. |
| I.18 | C | Repeated clears restore just the selected pole. Fresh response, other pole’s history and gain are correct. |
| I.19 | H | Supplies the trait bound and runs two complete passes in order. Check the edit for per-frame interleaving even when output matches. |
| I.20 | D | Explains the item mismatch and uses strict magnitude comparison on both polarities. Equality is excluded. |
| I.21 | A | Explains the length mismatch. Verifies exact delay, a zero-length wire, independent histories and a flushed tail. |
| I.22 | V | Explains dynamic dispatch and box type. Routes through every stage in order, preserving state. Empty rack passes the input. |
| I.23 | K | No partial update on conflict. Success records the requested value once and updates gain. Explains shared ownership and thread limits. |
| I.24 | J | Identifies the dependency default. Four feature selections and the tree agree after repair. All sample frames remain unchanged. |
| I.25 | X | Reproduces the backtrace, repairs finite inclusive tolerance relative to target, verifies both profiles, docs, WAV bytes and impulse plot. |
| I.26 | Y | Names both expected failing tests, keeps state across bars, and passes workspace tests in both profiles. Original WAV verifies at 950,400 frames and peak 11,136 counts. |
| I.26 | Z | Keeps the original and passes the two-file comparison. Computes onset 878,400 and explains why the attack and rounding can defer the first PCM difference. Discusses ownership and offline operations. |

## Close the session

For the facilitator only, the first different count is at frame 878,402.
The learner need not find this index. Discuss it after recording Task Z.

After the record is fixed, invite the reader's debrief before showing
worked answers. Ask for one specific change and the earliest place
it would have helped. Record whether the I.07 files survived through I.25,
whether I.24 kept the same project, and whether the two I.26 checks
succeeded. Playback is optional. Neither hearing a pleasant result
nor an automated replay establishes human understanding.

In a private summary report the book revision, platform, prior exposure,
setup outcome and time, active time per module, counts of all four
outcomes and unreached entries out of 27, first loss of independence,
capstone evidence, issues with lesson IDs, proposed changes and retest
status. Keep distinct attempts separate. Do not average away a failed
step. Recommend pacing acceptance only after all 27 entries pass
independently, including continuous I.01–18 and both ending checks.
Seek Rust, DSP and newcomer review of revisions. The owner decides
pacing. This trial does not authorize a release or device claims.
