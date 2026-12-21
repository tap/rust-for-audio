# Allocation follow-up review

2026-12-21 UTC · base [439f0a9](https://github.com/tap/rust-for-audio/commit/439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c)

**Ready for owner review of the offline allocator probe.** Independent
Rust safety and real-time review of
`76d158eeba80e23af2fb3d9ffef6a8a75d80e69e`, V09 and V12.

- [Allocator boundary](../../../tests/f06/allocation/main.rs#L10-L80).
  Calls forward unchanged to System. Layout, pointer ownership, zeroing,
  failure and reallocation semantics are preserved. Static wrapping
  atomics introduce no allocator recursion, locks or unwind on this host.
  Lines 85–108 check each method separately and an empty window.
- [Driver](../../../tests/f06/allocation/probe.rs#L5-L54). First use and
  repeated calls are bracketed. Nonzero counts fail. The schedule matches
  `budget.rs:181–211`. The [runner](../../../tests/f06/allocation/run.sh#L17-L45)
  requires status 2 for the planted pair at index 7 in both builds.
- The reviewer inspected source and checked shell syntax and whitespace.
  No independent binary, Miri, device or timing replay. The [author's checks](../../../tests/f06/allocation/README.md)
  cover Rust global allocator entries in the single-threaded fixture only.
  Hardware, other allocators and actual live backend checks remain open.

Owner adjudication pending. No new release or licensing decision.
