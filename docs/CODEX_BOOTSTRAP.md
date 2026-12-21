# Initial Codex task — Phase 0 RFC

Open tap/rust-for-audio in a repository-enabled Codex session. Check out the foundation branch (or import this package first; see IMPORT.md). Confirm exact commit, clean status, AGENTS.md and permissions. Do not assume chat history is available. Run independent review sessions against the same commit, using docs/audits/PROTOCOL.md; use the strongest available reasoning model for architectural/safety reviews, and a different context from the author; model selection is a suggestion, not a benchmark or requirement.

## Paste into first review session

Review the Phase 0 foundation RFC in this repository. Read AGENTS.md, README.md and every docs file. Act as the independent Rust language and experienced C++ newcomer reviewer using the common prompt in docs/audits/PROTOCOL.md. Find concrete contradictions, missing prerequisites, unjustified implementation choices and unverifiable claims. Record IDs/severity, location, evidence, closure criteria and limitations. Do not author chapters or implement features. Do not merge, change main, licenses, workflow permissions, or request secrets. Return report and verdict, with exact commit and any commands executed. Do not resolve your own review.

Repeat in separate independent sessions for remaining lenses. After reports are collected, authorize a consolidation/resolution PR, and re-review independently before owner merges the foundation. Do not claim audits occurred merely because prompts exist.

## Next authorized task after baseline approval

Implement a minimal infrastructure proof (M1/F08): pinned toolchain and lock, Cargo example with anchored source and regression test, intentional compiler error fixture, mdBook include and generated PDF proof, small CI with documented targets and permissions. Record actual commands/results and limitations; keep PR scoped. No full volume until pilot review. F01–F07 may run separately when authorized; never fetch or distribute Catenae source contrary to license/permissions. Resolve platform/toolchain choice through ADR evidence.
