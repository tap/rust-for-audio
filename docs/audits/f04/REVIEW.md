# F04 independent review · 2026-12-21 UTC

Target safety and verification lenses. Read-only review of
`f7be8488029a101c869ffc5832663c7578252952` and independent recheck of
`3a906423532685a31b46f8067ba2ea7174a41146` on this branch.

| Finding | Evidence and disposition |
|---|---|
| F04-01 · V14 · low | Unknown writable-alias evidence could pass a truthiness check. Require explicit false. |
| F04-02 · V14 · low | A consistent record for a different generation could pass. Check against the requested generation. |
| F04-03 · V17 · low | Distinguish the two enforced digests from observations requiring manual comparison. |
| F04-04 · V08 · low | A vector with two nonzero samples was described as a single impulse. Correct the input description. |

The first two cases were reproduced and added to the denials. Recheck
confirmed the checks in `tests/f04/preflight.py:44–65,121–159`, the
digest and input clarifications in `tests/f04/README.md:16,52–60` and
`tests/f04/reference.py:1–4`, matching source hashes and the 178-byte
payload. All four addressed in this PR. Ready for owner review within
the [synthetic scope](../../../tests/f04/README.md).

Reviewer did not execute the tests. The author and coordinator separately
replayed the corrected preflight. No live OS denial, independent observation
of executable page protections, native installation or release rights review.
Native use remains excluded. Owner adjudication pending.
