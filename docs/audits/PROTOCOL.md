# Adversarial review protocol

Status — proposed. See the [register](AUDIT_REGISTER.md) for completed reviews and open decisions. Use separate read-only review contexts, initially the same exact RFC commit; do not supply author's defense before findings. Human owner is adjudicator. Reviewer may use official/pinned primary docs and reproducible experiments; distinguish observed defects from suspected risks. Never ask reviewers simply whether the plan is good.

## Common prompt

"You are an independent adversarial reviewer of the specified foundation PR at its exact commit. Read AGENTS.md and all RFC files. Assume failure is possible; seek missing prerequisites, contradictions, unsafe assumptions, unsupported claims and feasibility blockers. Do not edit code, merge or approve your own work. Cite file path and section/line, concrete counterexample or reproducible evidence; label conjecture separately. For each finding provide ID, severity (blocker/high/medium/low), affected requirements/lesson IDs, consequence, proposed fix, measurable closure criterion. List assumptions reviewed and checks you could not run. Return verdict: block / revise / ready for owner review. Do not mistake LLM consensus for evidence."

## Independent lenses (append one to common prompt)

1. Rust specialist: challenge move/borrow/lifetime and trait comparisons, unexplained syntax, safe vs unsafe, idiomatic Rust, cfg/features, compile-fail strategy. Find counterexamples to overbroad language claims.
2. Experienced C++ engineer new to Rust: follow lesson path pretending you know no Rust or Cargo. Identify every forward reference and missing command or file, test whether learning tasks can be completed independently. Challenge too-fast progression and overreliance on C++ analogies.
3. DSP/real-time specialist: check sample/frame distinction, layout, routing, rate/time, state/reset, latency, aliasing/numerical tolerances and queue/transition deadlines. Challenge equivalence when block dependence, FMA or nonfinite inputs differ.
4. Catenae specialist: inspect pinned actual repository when allowed; distinguish library API, conceptual grammar and invented Rust model. Examine parallel routing, steady/with_block, workspace and permission risks; insist on F01–02 evidence.
5. Compiler engineer: challenge Clang frontend embedding, target/ABI, ORC symbol resolution and materialization, code lifetime, state migration, optimizer constraints, compiler cache keys and fallback. Separate actual in-memory implementation from direct-IR substitute.
6. Frontend/system architect: challenge Tauri IPC security, semantic model vs graph presentation, hierarchy, invalid edits, accessibility, device/UI scheduling, modular boundaries and cross-volume coupling.
7. Technical editor: test reader contract, progression, standalone volumes, consistency, exercise/solution quality, evidence vs illustration, unnecessary complexity and realistic scope.
8. Verification engineer: try to bypass CI gates, introduce drift in listings, compile-fail wrong reason, tautological numerical oracle, stale dependencies, unsupported platform or fake hardware guarantee. Propose reproducible checks.
9. Security/supply-chain reviewer: FFI alias/unwind/Send/Sync, JIT executable memory and untrusted inputs, reclamation, public PR secrets, dependency permissions/license, package provenance, resource exhaustion.

## Disposition workflow

Store reviews under docs/audits/ with reviewer lens, commit, date, evidence and limitations. Consolidate findings without erasing dissent; deduplicate by root cause. Assign an owner (or unassigned), resolution PR and closure evidence. Blocker/high must be resolved or explicitly accepted by owner with rationale and scope mitigation; unresolved safety/licensing blockers prevent related claims or distribution. Re-review changed material independently before owner approval. Medium/low may be tracked to milestone with documented owner decision. Update ADRs and baseline only after review. No automatic merge.

Use FINDING_TEMPLATE.md and AUDIT_REGISTER.md. For revisions, identify the exact candidate commit, compare each affected criterion with the change, and record any remaining gaps separately from implementation evidence still due. Only the owner can accept risk or approve the baseline.
