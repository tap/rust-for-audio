# Binding follow-up review

2026-12-21 UTC · base [3698042](https://github.com/tap/rust-for-audio/commit/36980427c5b1ce0668808f87d10b9e02368d22f5)

**Ready for owner review as static and symbolic checks.**
Independent recheck of `82f2e9f5451f58a8bccaef2cc9449bef89817751`,
`1320490150ac18e5fe804317eee27383f640da52` and the
[report](../../../tests/f04/BINDING.md) at
`1992954d65d74cfe2be18b00099fa4148a7c62b4`.

- **AUD-TGT-BIND-01 · Low · addressed.** Early successful return could
  leave the expected opcodes without running the checks.
  [caller.sh](../../../tests/f04/caller.sh) lines 31–42 now requires
  exact completion output and empty stderr, with a missing-output
  control. The reviewer verified all seven binary32 predictions.
- **AUD-TGT-BIND-02 · Medium · addressed.** A rejected fourth request
  left a pending third generation eligible. The
  [model](../../../tests/f04/lifetime.py) lines 46–53 and 199–211 now
  supersedes older requests before checking capacity. The reviewer
  checked six tests including 27 cold denials and separately exercised
  eight late-completion orders across active and stopped cases.

Bash syntax and whitespace passed. Static C execution was author
evidence only. AUD-TGT-02 and AUD-TGT-03 remain open. This does not
verify the generated entry, runtime mapping protections, aliases,
concurrent reclamation or executable lifetime.

Owner adjudication pending. No new release or licensing decision.
