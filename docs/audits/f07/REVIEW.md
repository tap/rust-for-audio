# F07 independent review · 2026-12-21 UTC

Frontend and verification lenses. Read-only review and recheck.
Initial verdict **revise** at `5bf6d053ed0281131d17e2fb4a1d0ce752ab2c5b`.
The reviewer rechecked `37a95caf654501c63f0500425b2b6a2fc5000cbb`
using Node 24.22.3, syntax checks, source digests and in-memory mutations.
Paths below start at `tests/f07`.

| Finding | Counterexample and closure on this branch |
|---|---|
| AUD-F07-UI-01 · medium · III.17 / V15 | The browser truncated 1,025 characters into a valid import that cleared undo. Removing the field limit in `index.html:44` lets the model reject it. The browser test checks pasted text, revision and undo. The reviewer verified both sides of the boundary in the model. |
| AUD-F07-UI-02 · medium · III.24 / V15 | The stall test could recover generation 1 after accepting revision 2. Both cases in `test.cjs:129–162` now mirror rebinding, cancellation and restart, rejecting stale generations. Forcing generation 1 failed both. |
| AUD-F07-UI-03 · medium · III.24 / V15 | Doubling the sample count passed a hard-coded byte total. `probe.js:62–64` now counts actual array bytes. Doubling reports 4,096 and fails both stalls. |
| AUD-F07-UI-04 · medium · III.08, III.13, III.19 / V07 | Minting new sibling IDs after swap passed. The exact tree assertions in `test.cjs:46–62` now detect that change through swap, undo and reload. The heading also covers mono input. |

The separate Tauri review of `d7ea7e47f6650481922b766cb4602ec0f857ce74`
returned **revise**. Static recheck at
`e5506107fa762707efcaa8c5dba9385925ddb8aa` confirmed both fixes.

- **AUD-F07-UI-05 · low · III.02.** A rejected schema looked like an
  unavailable host. `editor.js:145–150` and `browser.cjs:76–93`
  distinguish a match, wrong version and generic denial.
- **AUD-F07-UI-06 · low · III.02 / V15.** A length-only implementation
  could pass. `desktop/src/main.rs:96–120` now requires rejection of
  the 17-byte wrong version and acceptance of the correct tag afterward.

The reviewer inspected the Tauri 2.13.1 mock dispatcher and local URL
classification. Origin checks do not enforce a path per request. The
navigation predicate has its own test. The reviewer did not run Chromium,
Cargo, a live webview, assistive technology or audio. See the author
[page replay](../../../tests/f07/README.md) and
[desktop evidence](../../../tests/f07/desktop/README.md).

The final recheck at `2787b1404f7a630617bac8254d808870c9623480`
confirmed the explicit plugin runtime type preserves policy. The reviewer
checked the recorded build, test and lint results and both desktop digests.
This record supplies the pending review link identified in that check.

Ready for owner review of the synthetic model and mock caller checks.
Installed permissions, recording and file doubles, real rendering and
audio-load evidence remain open. Owner adjudication pending.
