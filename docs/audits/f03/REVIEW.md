# F03 independent review · 2026-12-21 UTC

Compiler and verification lenses, read-only, against
`670d05cd3252bc35d314bf19a451d9351ce570d0` from `a5e8487`.
Ready for owner review as a fixed IR and ORC definition experiment.

- `tests/f03/probe.cpp:76–115` restricts the virtual sources and tests
  named frontend failures. Lines 129–166 and 183–198 check the optimized
  operations, dependency exclusions and exported interface.
- Lines 169–174 and 216–230 stop before lookup and abort unexpected
  materialization. LLVM 19 `Core.h:1953–1991` supports retaining the
  duplicate definition unit on the lvalue error path.
- The reviewer checked source, runner, virtual inputs, library hashes and
  whitespace. No independent build or native execution. The author's
  traced and untraced replays are recorded in the [experiment](../../../tests/f03/README.md).

**F03-01 · low · V14 replay.** The runner checks two libraries automatically.
Compare the other printed fingerprints manually with the table in the
experiment, including IR path changes. This review note records the
clarification for this branch. The trace only covers the listed syscalls
after the marker.

F01 specialization, bounded compilation, target admission, forced
execution, V08/V14 runtime comparisons and V17 remain unverified. No
approval of those operations is implied. Owner adjudication pending.
