# Editor follow-up review

2026-12-21 UTC · base [22b6826](https://github.com/tap/rust-for-audio/commit/22b68269947badedc4172296d6c81e80f58a5612)

**Ready for owner review within the installed mock scope.** Independent
frontend and verification review at `3813fe5` initially recommended revision.
Rechecked the source and runner at `1f1628ef76e13e10b379cd4260fb978fce275490`.

**AUD-F07-UI-07 · medium · R4 / III.02 / V15.** Tauri 2.13.1
`src/app.rs:1852–1857` replaces the dispatch handler on each registration.
The original mock installed a second handler over the one under test.
Removing the real schema registration could therefore pass unchecked.

[The fix](../../../tests/f07/desktop/src/main.rs#L122-L174) preserves the
normal registration in the schema mock and isolates the two counting
doubles in a separate mock. The [runner](../../../tests/f07/desktop/verify.sh)
also requires the exact success marker. The reviewer confirmed both
source blobs and checked Bash syntax and whitespace. The author verified
that removing the shared handler now fails the valid request.

[Local installation evidence](../../../tests/f07/desktop/README.md)
covers the generated capability and supplied mock caller identities only.
The reviewer did not build or execute a live webview. Real navigation,
native installer behavior, frame identity and resource bounds remain open.

Owner adjudication pending. No new release or licensing decision.
