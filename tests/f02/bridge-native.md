## Independent native F02 review

Reviewed project `f6a49cccb33c99818a300e57e845aeb43320890d` and revision `f5ef0dc3daafd7e825d2ff3919380372e6c9c29d` against local Catenae `d98523026da5c09570cbcccb02450ed704ae1dd9`. Line numbers refer to the revision. Paths below refer to tests/f02 and upstream include/catenae. Static review only. I did not build, execute or inspect logs.

- **ABI and creation.** bridge.cpp 11–39 and owner.rs 6–35 agree on C linkage, opaque pointer and scalar widths for Linux x86-64. f02_create initializes typed, aligned storage per graph. chain.h 99–107 and 1235–1265 separate persistent state from workspace. A preallocation fault transfers nothing. After initialization the unique owner unwinds locally on failure and releases only on success.
- **Processing.** owner.rs 46–73 checks equal lengths of 1–64 mono frames and finite unit-range input. Initialized, disjoint four-byte-aligned slices supply at most 256 bytes each. f02_process borrows them synchronously under exclusive access, checks the returned count and silences late failure before Rust quarantines the owner (bridge.cpp 51–66). chain.h 1481–1506 and 1843–1869, gain.h 143–194 and delay.h 56–76 support half gain followed by two stored samples without retained caller pointers.
- **Reset finding.** README.md 23–25 overstates workspace reset. f02_reset reuses the allocation and resets state (bridge.cpp 42–49, chain.h 1331–1346, stage_traits.h 691–699). Clarify that scratch persists without a clearing guarantee. Native reset and processing are nonthrowing. The injected late exception tests wrapper containment. A native trap remains fatal.
- **Cleanup and counts.** f02_destroy deletes once before reporting synthetic cleanup failure. Drop never retries. f02_count exposes only thread-local totals (bridge.cpp 17–30, 68–75, owner.rs 82–99, 170–200).

**Revision check.** The private module hides the pointer and quarantine flag. The added reset selector matches both signatures. Injecting failure after native reset yields status 2. owner.rs 179–186 checks subsequent silence, blocked processing and reset, and balanced destruction.

Direct single-frame controls and Rust isolated, peer-reset, peer-destruction and shared-history trials distinguish expected responses of +¼ and −⅛ (bridge.cpp 81–95, owner.rs 102–128, 191–196). run.sh 38–67 checks trait, link and altered-gain failures.

**Verdict.** No blocking ownership defect for this confined offline fixture. V09 sanitizer evidence remains open. Require F05 before threaded use.
