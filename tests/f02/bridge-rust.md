# F02 independent Rust and ABI review

**Accept the confined offline experiment** at `f6a49cccb33c99818a300e57e845aeb43320890d` under docs/FEASIBILITY.md lines 21–25, docs/ARCHITECTURE.md lines 98–108 and docs/VERIFICATION.md line 60. Static inspection only. I used the pin and semantic mapping in tests/f01/README.md lines 9, 37–41 and 49. I did not rerun builds or independently audit upstream internals.

Paths below are relative to tests/f02. The five C declarations in owner.rs lines 5–17 match the target pointer, integer, sample and size conventions in bridge.cpp lines 14–15 and 27–75. All entries are nonthrowing. No Rust callback can unwind through them. Native traps remain fatal.

- **Create** in bridge.cpp lines 19–39 resets embedded storage before release. Both injected failures leave no Rust owner. NonNull rejects null in owner.rs lines 26–34.
- **Process** in owner.rs lines 45–67 uses disjoint initialized slices with shared input and exclusive output and checks equal lengths, 1–64 mono frames and sample domain before entry. Each aligned span covers at most 256 bytes. Rejection clears output. Native late failure clears it again and poisons the owner via status (bridge.cpp lines 50–65).
- **Reset** reuses live storage exclusively and refuses poisoned owners (owner.rs lines 36–43, bridge.cpp lines 42–48). Reset exceptions lack an injected test.
- **Destroy and count** use one matching delete even on reported cleanup failure and scalar thread-local observations (bridge.cpp lines 28–31 and 67–74, owner.rs lines 76–87 and 157–181). Aggregate totals corroborate ownership review.

Peer reset, destruction and deliberately shared history distinguish interference (owner.rs lines 89–115 and 172–177). Plain samples satisfy both thread traits. Separate checks reject owner transfer and sharing (owner.rs lines 143–155 and run.sh lines 38–50).

Before reuse, isolate Owner in a child module. Its current module can duplicate its pointer in safe code (owner.rs lines 19–24). No inspected caller does so. F05, real-time qualification and dynamic safety checks remain open.

## Inspection only · `f5ef0dc3daafd7e825d2ff3919380372e6c9c29d`

Both findings resolved. The module hides pointers and foreign declarations (owner.rs lines 2–25). C++ translates injected reset failure to 2 (bridge.cpp lines 42–49). Rust quarantines the owner (owner.rs lines 37–59). Lines 179–186 assert silence, rejected retry, zero processing calls and balanced destruction. No builds run.
