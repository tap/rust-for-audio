# Pedagogy — draft

## Reader contract

Assume RAII, templates, concepts, pointers, C++ concurrency, numerical DSP, filters and audio pipelines. Assume no Rust syntax, Cargo, editions, ownership rules or Rust idioms. Avoid teaching C++ all over again. Never use an unexplained Rust feature as if it were obvious: introduce it locally or defer it; small necessary boilerplate may be identified and explicitly deferred with a lesson reference.

## Lesson sequence

1. State the language question and a recognizable DSP problem.
2. Start with minimal code, identify the file, imports, setup and exact commands; distinguish runnable programs from excerpts.
3. Walk through new syntax and semantics line by line, including inferred types, reference/value status, mutation, moves, allocation and evaluation order where meaningful.
4. Bridge from familiar C++ with a side-by-side example; say exactly where the equivalence breaks. C++ move leaves a usable moved-from object; Rust moves invalidate the original value. Traits are not class inheritance. Lifetimes describe reference validity relationships, not object lifetimes that can be extended by annotations.
5. Make the compiler angry: one intentional failure, expected error category/diagnostic (verified), explanation and correction. Early lessons include how to read caret spans and rustc --explain.
6. Listen/measure: generate original tones, impulses, notes or chords, at conservative output amplitudes and with fades when appropriate. Provide numeric expectations and units; plot measured results, not idealized ones labeled as evidence.
7. Under the hood when relevant: data layout, borrowing, ownership, iterator consumption, dispatch, allocation and optimizer effects. Distinguish specification from observed compiler implementation.
8. Exercises: at least recall, modification and transfer tasks; give predicted observable outcomes and separate runnable solutions. Encourage trying before reading answers.
9. Road to Catenae: explain why the concept matters for the evolving architecture without assuming later chapters.
10. End with a summary and a readiness check.

## Example progression

Start with terminal samples; render a WAV early after basic control flow with a clearly identified library/API. Reuse gain, oscillators, delay, filters and events. Use small self-contained examples for early lessons; migrate to reusable crates only after modules and crates are introduced. Keep advanced optimizations off by default.

For ownership show ownership before/after, then shared references versus exclusive references, disjoint slicing and explicit lifetime relationships. For iterators show an imperative loop first, closure syntax and captures, iterator Item types and laziness before chaining adaptors. For traits show a concrete struct, behavior contract, implementation and generic caller before associated types, dynamic dispatch and object-safety/dyn compatibility.

## Accessibility and independent learning

Diagrams need text equivalents, labels, units and nonspectral color distinctions. Code is selectable and not presented only as images. Explain terminal setup cross-platform when supported. Include links to canonical official documentation; avoid relying on internet access for core examples after dependency setup. Never require audio playback to understand a result: provide measurable alternatives. Each volume begins with prerequisites and a runnable baseline snapshot; no later volume required for its capstone.

## Pilot evaluation

Pilot I.03 (program anatomy), I.09–10 (ownership/borrowing as a paired lesson), I.18 (traits). A reader unfamiliar with Rust should be able to explain each token, predict move errors, select a safe buffer signature and modify a processing stage. Review with a C++ engineer and Rust specialist. Use verified examples; record actual reviewer feedback, not an invented learner study.
