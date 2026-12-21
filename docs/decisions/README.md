# Architectural decision records

All proposals below are **Pending**, not accepted choices. Record owner/date, alternatives, tradeoffs, evidence, review and reversal triggers. Supersede decisions with a new ADR, never rewrite accepted rationale.

| ADR | Proposal | Alternatives / evidence needed |
|---|---|---|
| 0001 | mdBook + anchored Cargo sources; generated PDFs | Other authoring/export chains; F08 |
| 0002 | Pin edition 2024 and tested stable toolchain | Toolchain/MSRV/platform constraints |
| 0003 | Catenae pinned external dependency through narrow C ABI | Upstream stable API vs custom bridge; F01/02 |
| 0004 | Recursive semantic AST with stable node IDs and explicit port contracts | General graph vs recursive expressions; F01 and round-trip tests |
| 0005 | Tauri 2, TypeScript/Svelte/SVG, Canvas plots | Other frontend libraries and rendering alternatives; F07 |
| 0006 | Embedded Clang + LLVM ORC actual Catenae first; optional direct IR | External compiler fallback (not in-memory), native lowering, MLIR; F03/F04 |
| 0007 | Bounded publication/ack retirement, explicit state migration | Retain until stop, stop/restart, other reclamation; F05/F06 |
| 0008 | Strict float defaults; explicit opt-in optimizations | Relaxed numerics by specified tolerances; differential evidence |
| 0009 | Public repo, book/code licensing pending | Owner decides separate licenses and Catenae permissions |
| 0010 | Reference execution and differential testing | Static-only or independent analytical reference; verification pilot |
