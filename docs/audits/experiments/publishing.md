# Publishing follow-up review

2026-12-21 UTC · base [439f0a9](https://github.com/tap/rust-for-audio/commit/439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c)

**Ready for owner review for the G1 fixture.** Follow-up to F08-UI-01
and V16. Independent review of `823ec730c2b7d76d18f4c09d330f8c31445dc9e3`
challenged the rendered trace check with nearby incorrect gains.

**F08-VIS-01 · Low · addressed on re-review.** A 25 × 25 search window
could accept gains 0.375, 0.4, 0.6 or 0.625. At
`ba9e28ac982d442973f95e716d35bd3ff08bc532`,
[proof.py](../../../tools/proof.py) lines 180–207 narrow it to
13 × 13. [Regression tests](../../../tools/test_proof.py) lines
162–178 challenge placement and data. Independent in-memory PDF
replay accepted 0.5 and rejected all four substitutions plus 0.25
at the visibility check. Whitespace checks passed.

The author [replayed the suite and inspected the pages](../../../tools/README.md).
The reviewer ran the focused check only. The sampled marker test depends
on the stylesheet and cannot certify exact values or general legibility.

Owner adjudication pending. No new release or licensing decision.
