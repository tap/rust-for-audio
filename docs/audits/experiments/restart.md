# Restart follow-up review

2026-12-21 UTC · base [23ce4bb](https://github.com/tap/rust-for-audio/commit/23ce4bbd460be935bff927cdb05e720aa3b0abfd)

**Ready for owner review for confined offline restart.** Independent
native and Rust safety review of `0028af0db687f039fbbeb7073757ef42c1e348db`
for F02/F05, V04 and V09–10.

[restart.rs](../../../tests/f02/restart.rs) lines 19–60 keep unique
ownership on one thread and introduce no raw access. Lines 62–119 check
the stopped interval and the reset candidate against untouched silence.
Cancellation, failed construction and failed reset preserve the outgoing
two-sample tail. Shutdown with a full pending slot needs no further native
processing. Counts advance by six initializations, six destructions and
13 processing calls. The [report](../../../tests/f02/RESTART.md) limits
these observations to aggregate counts and reuse after reset.

**AUD-F05-RESTART-01 · Low · addressed.** The initial ordinary runner
could miss substitution of a different successful caller. Re-review of
[run.sh](../../../tests/f02/run.sh) lines 49–65 and 137–146 confirmed
both modes require the restart marker and exact retained-history failure.
The author's substitution returned zero but failed the marker check.

The reviewer verified source digests, Bash syntax and whitespace.
The author ran ordinary and C++ sanitizer checks. No independent native
execution or access to private logs. Thread transfer, migration, live
swap, retirement byte caps and per-handle accounting remain open.

Owner adjudication pending. No new release or licensing decision.
