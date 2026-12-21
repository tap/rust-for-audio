# Pilot follow-up review

2026-12-21 UTC · base [22b6826](https://github.com/tap/rust-for-audio/commit/22b68269947badedc4172296d6c81e80f58a5612)

**Ready for owner review of the setup companion.** Independent newcomer
and verification review at `f15aff0` initially recommended revision.
Rechecked `f7fbbac7db54a5a3132b179826db74936e866f6d`. Both findings
are addressed on this branch.

- **PIL-SET-01 · medium · M2 / I.01–02.** Setting `CARGO_TARGET_DIR` to
  `/dev/null/target` gave a passing isolated build and a failed trial-shell
  Cargo run. The [preflight](../../../tools/pilot-preflight.sh#L13-L16)
  now stops before masking an override. The reviewer verified exit 1 for
  invalid and empty overrides, success after unsetting, and the added
  [regression checks](../../../tools/test-pilot-preflight.sh#L24-L26).
- **PIL-SET-02 · low · I.01.** The Mac route assumed an existing Homebrew
  setup. The [guide](../../PILOT_SETUP.md) now includes installation and
  PATH guidance and delays Python selection until the final Bash session.

Whitespace, Bash syntax and the setup regression suite passed on Linux
x86-64 with Bash 5.2.37, GCC 14.2, Python 3.12.14, rustup 1.28.2 and
Rust/Cargo 1.88.0. The author verified the pilot tree was unchanged.
No installation, macOS or WSL replay by the reviewer. This is setup
evidence only. Both human outcomes and pacing acceptance remain open.

Owner adjudication pending. No new release or licensing decision.
