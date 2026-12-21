# Architectural decision records

All proposals below are **Pending**, not accepted choices. Record owner/date, alternatives, tradeoffs, evidence, review and reversal triggers. Supersede decisions with a new ADR, never rewrite accepted rationale.

| ADR | Proposal | Alternatives / evidence needed |
|---|---|---|
| 0001 | mdBook includes and generated PDFs | Compare exporters against F08 listing, diagnostic and release controls. |
| 0002 | Edition 2024 and a tested stable toolchain | Record minimum versions, host and isolated embedded targets under V02–04. |
| 0003 | Pinned Catenae through a narrow C ABI | Compare upstream interfaces with a custom bridge. Require F01–02 ownership evidence and F05 before transfer. |
| 0004 | Recursive AST with stable session IDs and typed ports | Compare general graphs with the [project text and session contracts](../ARCHITECTURE.md#model-and-identity). Require F01 and V15 identity fixtures. |
| 0005 | Tauri 2, TypeScript/Svelte and SVG, with Canvas plots | Compare alternatives under F07. Record [caller authority](../ARCHITECTURE.md#authority-and-limits), packaged capabilities, navigation restrictions and V15 accessibility evidence. |
| 0006 | Embedded Clang and ORC first, optional direct IR | F03–04 and V14 distinguish actual calls from external builds or alternative lowerings. Record cache identity, memory policy and denial behavior. |
| 0007 | Bounded publication and retirement with explicit state transitions | Compare bounded retention and controlled restart under F05–06. Require real-backend lifetime and timing evidence. |
| 0008 | [Strict arithmetic](../ARCHITECTURE.md#arithmetic-modes) by default | Require V08/V14 contraction, subnormal and nonfinite controls for each supported mode before allowing optimizations. |
| 0009 | Public project with separate book and code decisions | Owner reviews [permissions by operation](../FEASIBILITY.md#f01--native-semantics-and-permissions) and V17 inventory per pin. Exclude unknown rights. |
| 0010 | Reference execution and differential testing | Compare independent predictions and direct native traces. Require V14 backend identity and F06 before live reference use. |
