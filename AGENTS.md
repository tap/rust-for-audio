# Agent instructions

Apply these instructions throughout the repository unless a more specific AGENTS.md applies. The foundation is an RFC until the owner approves it. Treat draft requirements as the intended baseline; do not silently promote hypotheses to decisions.

- Target expert C++ and DSP readers with zero Rust experience. Introduce syntax, semantics and tooling before relying on them. Use C++ analogies with explicit limitations.
- Preserve the four-volume arc: Rust foundations; composable DSP and actual Catenae C++ integration; a Tauri structural editor; Clang/LLVM ORC native in-memory JIT. A native Rust model is educational/reference code, not the actual Catenae library.
- Read the charter, curriculum, pedagogy, architecture, verification, style guide and relevant ADRs before substantive changes. Keep stable lesson IDs and update dependencies when altering sequencing.
- During Phase 0, do not author the full book or implement the product. Only foundation revisions and explicitly authorized feasibility spikes.
- No hand-copied executable listings. Source and verify them in real projects; include anchored excerpts. Label pseudocode, conceptual snippets and expected failures. No invented compiler diagnostics, benchmark results, external APIs, citations or test outcomes.
- Verify external API behavior against pinned versions and official docs. Record versions, revisions and licenses. Do not vendor unlicensed material, secrets, personal data or private work material.
- Keep audio processing independent of GUI and compiler; no allocation/deallocation, blocking, I/O, unbounded work or JIT materialization on the callback path. Validate inputs off-thread. Safe Rust does not imply real-time guarantees. Unsafe and FFI boundaries require explicit documented invariants and independent review.
- Preserve float semantics by default; document tolerances, rounding, state and latency. Never silently enable fast-math or change stage semantics.
- Before proposing changes run applicable checks in VERIFICATION.md; report exact commands, versions, outcomes, skipped checks and limitations. Never claim a test ran if it did not. No suppressing failing checks just to pass.
- Separate author and reviewer contexts. Audits must cite file/section and evidence. Open findings remain visible until disposition and re-review.
- Use small reviewable commits and PRs; avoid unrelated changes. Never merge or alter protected branches, license choices, permissions or CI secrets without owner authorization. No auto-merge.
