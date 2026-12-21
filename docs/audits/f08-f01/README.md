# First implementation reviews · 2026-12-21 UTC

**Update.** The [independent re-review](review-2/README.md) supersedes the initial recommendation for the revised commits. The original findings and judgments below remain historical evidence.

## Original recommendation

**Revise both drafts before merge.** Retain the working examples and measured traces. Repair the checks that can accept incorrect evidence. The [coordinator replay](REPLAY.md) supplements the nine reports below.

| Candidate against [main at b0bd5ff](https://github.com/tap/rust-for-audio/commit/b0bd5fff55b6a4db9c4a751f248c625979270ccf) | What the results support | What remains open |
|---|---|---|
| [#5 · F08](https://github.com/tap/rust-for-audio/pull/5) · [8d1416b](https://github.com/tap/rust-for-audio/commit/8d1416b64182c2b4ecb61b4ef440623185b62993) | The original example runs and [hosted checks passed](https://github.com/tap/rust-for-audio/actions/runs/50865726961). | Altered copies also passed with wrong release output, an unrelated diagnostic in the listing or an unapproved synthetic file. Hold M1 acceptance. |
| [#6 · F01](https://github.com/tap/rust-for-audio/pull/6) · [393fde4](https://github.com/tap/rust-for-audio/commit/393fde476d261b9666bfc52bf60f256cb1e9d413) | Keep the evidence for channel splitting, flattened serial types and 21 host frames in the tested 2× path. Preserve project grouping and keep fixed blocks model-only. | The chunk probe measures run length by violating a native invariant. Replace it before generalizing. Keep upstream artifacts local and native export disabled. |

## Independent verdicts

Nine separate AI review contexts received the same commits and [protocol](../PROTOCOL.md), with a distinct lens each. Reviewers had read-only access to the candidates. Mutations were local to scratch copies. All nine recommend revising #5. Five found #6 ready for owner review within their lens, including one with a correction. Four recommend revision. The contract counterexample drives the overall recommendation for #6.

| Report | #5 | #6 |
|---|---|---|
| [Rust](RUST.md) | Revise | Ready for owner review |
| [C++ newcomer](CPP.md) | Revise | Ready for owner review |
| [DSP and real time](DSP.md) | Revise | Ready with correction |
| [Catenae](CAT.md) | Revise | Revise |
| [Compiler](JIT.md) | Revise | Ready for owner review |
| [Frontend and systems](UI.md) | Revise | Ready for owner review |
| [Technical editing](EDIT.md) | Revise | Revise |
| [Verification](VER.md) | Revise | Revise |
| [Security and supply chain](SEC.md) | Revise | Revise |

## Finding register

21 original findings map to ten changes. Seven high, eleven medium and three low ratings include overlapping observations. Each row uses the highest submitted severity. Individual reports preserve the rationale, differing ratings, exact locations, checks and limits. File paths inside reports refer to the reviewed commits.

All rows are **open, unassigned**. Owner disposition and rationale, resolution PR and commit, and independent re-review evidence are pending for each. For each fix, record the exact replacement commit, rerun both the original and counterexample, and link the evidence before closing. Under the protocol, high findings require resolution or explicit owner acceptance with rationale and mitigation. Only the owner can accept risk.

### #5 · Publishing

| Priority and finding IDs | Change and measurable closure |
|---|---|
| High · [F08-RUST-01](RUST.md), [F08-CPP-01](CPP.md), [F08-VER-01](VER.md), [F08-JIT-01](JIT.md) | Bind G2 to the actual anchor, move and final read. Compile the standalone listing too. Reject an E0382 in hidden setup at the original coordinates even if the displayed listing also fails. |
| High · [F08-DSP-01](DSP.md), [F08-VER-02](VER.md), [F08-JIT-02](JIT.md) | Require the named test to run and pass in debug and release. Compare both binaries with the nine-frame oracle. Reject absent, ignored and wrong-gain release variants separately. |
| High · [F08-SEC-01](SEC.md), [F08-CAT-01](CAT.md) | Build from reviewed inputs and check expected assets before sealing a record. Reject or exclude ignored synthetic files present at build time. Retain rejection of later substitutions. No disclosure observed. |
| Medium · [F08-RUST-02](RUST.md), [F08-CPP-02](CPP.md), [F08-EDIT-02](EDIT.md) | Verify the exact borrow edit and intended move. Reject a partial move and a second allocation even with identical printed values. A direct clone can already trip a test that relies on literal source text. The shadowing case bypassed the full suite. |
| Medium · [F08-EDIT-01](EDIT.md) | Bind all printed commands to the reviewed replay. Fail for package drift in either format. |
| Medium · [F08-VER-03](VER.md) | Match complete PDF blocks to their own headings in order. Reject appended code and a G2/G3 swap. |
| Medium · [F08-UI-01](UI.md) | Preserve the plot and a selectable description in print. Fail separately for a hidden image or missing peak values and frame indices. |

### #6 · Native semantics

| Priority and finding IDs | Change and measurable closure |
|---|---|
| Medium · [F01-CAT-01](CAT.md), [F01-VER-01](VER.md), [F01-DSP-01](DSP.md), [F01-EDIT-01](EDIT.md) | Feed seven distinct in-range tags through a conforming stage. Record call lengths separately. Require bit-identical audio for both partitions and the default chain, with pieces [4,3] and [2,4,1]. Reject replayed samples and wrong schedules. Scaling the probe alone would still violate split invariance. |
| Medium · [F01-SEC-01](SEC.md) | Isolate the caller and verify all Catenae headers resolve within the pinned build tree. Plant a duplicate sibling header and confirm it cannot affect compilation. No such header was present in the candidate. |
| Low · [F01-EDIT-02](EDIT.md) | Compare the dry tag exactly or document its tolerance explicitly. Verify the chosen behavior on a one-step binary32 change and retain the wet-channel time-shift control. |

No change to the baseline design, permissions or licenses is proposed here. The Rust bridge, editor, JIT, hardware deadlines, learner pilot and release authorization remain separate decisions.
