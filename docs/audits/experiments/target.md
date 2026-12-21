# Target follow-up review

2026-12-21 UTC · base [462b356](https://github.com/tap/rust-for-audio/commit/462b356c59ab073cf030c48d78e64d4cfcc3914a)

**Ready for owner review of an exclusion.** The [native target
audit](../target/REVIEW.md) at `a8a7044b4df38d09600d4baddafe4dbe4ee0c838`
keeps generated calls disabled, including offline calls.

A separate compiler reviewer confirmed the three blockers at lines
36–78. The inventory describes candidates only. The reviewer checked
both top-level pins and independently walked the ELF dependencies with
a second parser. The 11 additional direct and four transitive candidates
gave the same 17 files, 46 dependency references and inventory digest
as the [static helper](../target/inventory.py). The reviewer also
confirmed the distinct scalar predictions at input ½ and checked
whitespace. No actual loader trace, target execution or native call.

Both reviewers reproduced AUD-TGT-C01 and AUD-TGT-C02 at the merged
base. The fixes and their regression tests are a separate change.
Fixing the checks cannot close the three admission blockers. The first
priority is to compare runtime resolutions against an independently
trusted set of inputs while keeping generated calls disabled.

Owner adjudication pending. No new release or licensing decision.
