# Pedagogy — draft

## Reader contract

Assume RAII, templates, concepts, pointers, C++ concurrency, numerical DSP, filters and audio pipelines. Assume no Rust syntax, Cargo, editions, ownership rules or Rust idioms. Use the [first use map](CURRICULUM.md#first-use-map) to distinguish what readers run, explain and write. A supplied helper needs an explained interface, failure behavior and a lesson ID for the deferred implementation.

## Lesson sequence

1. State the engineering question, prerequisite IDs and observable outcome. Identify the exact starting files and commands.
2. Walk through new syntax and semantics, including inferred types, references, mutation, moves, allocation and evaluation order where relevant. Use a C++ comparison with explicit limits or briefly explain its omission. Traits describe behavior. Lifetime annotations express validity relationships and cannot prolong storage.
3. Ask for a prediction. Demonstrate success, a relevant failure and recovery. Choose evidence by outcome. Teach caret spans and rustc --explain at the first applicable diagnostic.
4. For audio, use original stimuli, conservative levels and appropriate fades. Give units and numeric expectations. Distinguish measured plots from predictions and observed optimizer behavior from language guarantees.
5. Set recall, modification and transfer tasks. End with a readiness check and explain the connection to the evolving audio system using concepts already taught.

| Lesson | Success observation | Failure and recovery to demonstrate |
|---|---|---|
| I.01 | Selected toolchain creates the project | Missing tool in shell search path, repair and repeat |
| I.10 | Exclusive borrow changes the original samples | Overlapping live borrows fail at the intended use, shorten the overlap and recheck |
| III.11 | Keyboard selection reaches the named port | Cancel an invalid connection and verify focus returns to its source |
| IV.30 | Aligned transition stays within declared peak and time budgets | Reject an over-budget transition and preserve the old output |

## Ownership predictions

At I.09–10 use one gain task. In C++, std::move casts to an xvalue. Identify the operation selected and its type-specific postconditions. Compare the cast alone with actual move construction and guard any subsequent element access by checking the source size. In Rust, a by-value read of a Copy sample leaves it initialized. Moving a Vec leaves its source place uninitialized until reassignment. Predict the rejected read, valid reinitialization of a mutable binding and permitted accesses during and after a borrow. Verify predictions with pinned fixtures.

At I.13 move a non-Copy field from a suitable struct, read an untouched sibling and check the rejected whole-value use. Explain the restriction on moving fields out of a type implementing Drop. Revisit capture at I.16 and trace a Vec of f32 at I.17. Shared iteration yields `&f32`, exclusive iteration `&mut f32` and consuming iteration `f32`. Predict when the source is usable again in each case. Keep Item concrete until I.20 checks associated-type equality after traits and generic callers.

## Exercise evidence

Key each prompt, starter, observable constraints, assertion or rubric, worked explanation and separately tested solution by exercise ID. Keep answers separate until the attempt. For predictions require a reason and a runnable demonstration. At M2 and chapter review, have a reviewer derive acceptance from the prompt and starter alone. For each modification and transfer task record how the same checks distinguish the starter, a plausible wrong answer and the solution. I.10 must specify in-place gain and inspect the caller's original samples after return. Correct samples in a new buffer alone fail.

For compiler errors, V06 must match the intended category and primary span in the displayed anchor, including the conflicting uses for borrow errors. Reject unrelated primary failures. Compile a minimal repair with identical pins, flags, dependencies, edition and target. F08 must reject a fixture with only the same error in setup. Retain the diagnostics and repair result.

## Accessibility and independent learning

Give diagrams text equivalents, labels, units and cues beyond color. Make code selectable. Explain terminal setup on each supported platform. Link official references and provide numeric alternatives to playback.

## Pilot evaluation

M2 supplies a tested starter, prerequisite sheet and short guided examples for each jump below. Use one continuous learner project or explicitly identify each replacement snapshot. Require a C++ DSP reader new to Rust to attempt every task independently after preparation.

| Entry | Supplied preparation | Individual evidence |
|---|---|---|
| Empty editor → I.03 | I.01–02 installation, shell, creation and target selection | Create and run the project, explain each sample expression token and predict the printed value. |
| Working I.03 → I.09–10 | I.04–08 bindings, scalar conversion, functions, loops, arrays, vector construction and indexing | Vary gain and duration, check peak and frames, diagnose the writer error. Make the ownership predictions above and choose an exclusive vector parameter for in-place gain before slices. |
| Working I.10 → I.18 | I.11–17 subset covering slices, fields, methods, receivers and concrete sample iteration | Trace a mutable receiver, implement a changed one-pole stage under the taught trait and check a predicted impulse response. |

Record the attempted answer or edit, observed result, setup help, hints, unexplained tokens and named deferrals per task without personal details. Require correct independent completion of each outcome. Revise the bridge and retest any assisted, blocked or incorrect step. Obtain independent Rust, DSP and newcomer reviews before owner pacing acceptance. M2 evidence covers only supplied material. At M3 repeat I.01–18 continuously, including I.05 overflow, I.07 writer failure and I.17 source reuse.

Before expanding M5, trial III.01–03 with a Rust-qualified reader new to web development. From the starter, launch the shell, trace a frequency event through serialization and host validation, predict rejection and handle the error, then change a second control unaided. Record interventions and retest revised steps by the same rule. F07 measures prototype behavior separately.

## Independent release replay

At M3–M6 use a fresh directory on each declared target with only that volume's tagged source, immutable starting snapshot and documented prerequisites. List authorized local inputs and acquisition steps. Missing starting data must fail explicitly. After dependency preparation replay printed steps offline. Record first result, capstone checks, end state, commands, dependency evidence and matching HTML/PDF tag and digests. No previous working checkout or later volume may be required.

| Gate | Start and first observation | End check |
|---|---|---|
| M3 | Empty project and terminal sample | Verify the offline synthesizer WAV and tests |
| M4 | Rust DSP baseline and reset impulse | Verify engine, separately authorized Catenae callers and admitted device profile |
| M5 | Reference engine, nested session and working shell | Complete the [editor walkthrough](CURRICULUM.md#editor-entry) without the compiler |
| M6 | Load the supplied expression and reproduce reference output before building the compiler | Complete the [offline and native walkthroughs](CURRICULUM.md#compiler-entry), including failure recovery |

At M1/F08, M2 and each volume entry (M3–6), replay the printed steps offline in a clean directory after dependency setup. Change only the starter's gain. The named numeric check must fail despite a correct solution being present, then pass after restoration. Reproduce and repair a separate intended compiler error. Keep local-only Catenae inputs and outputs outside the public release. Verify the unrestricted baseline independently and withhold native credit wherever authorized evidence is missing.
