# Reader PDF follow-up review

2026-12-22 UTC · base [e673512](https://github.com/tap/rust-for-audio/commit/e67351229a16aec6300e2d6945cfe8bcc6682c83)

**Ready for owner review as an automated reading draft.** Independent
publishing and verification review against R6 and V16–17. Checked
[the builder](../../../tools/reader.py), [tests](../../../tools/reader_tests.py),
[workflow](../../../.github/workflows/reader.yml) and
[download notes](../../../tools/READER.md) through
`f342b1f5ae6b0f91255f77acf8d8bf2c0c93a222`.

- **AUD-PDF-CMD-01 · Medium · addressed.** At `f3034ab` removing
  whitespace let merged command tokens pass. Replacing a substring
  could also break quoted text. At `a22a979` only the known Cargo
  pattern wraps, and command text keeps internal spaces. Both
  malformed spacing variants and the quoted literal were checked.
- **AUD-PDF-LIST-01 · Low · addressed.** Tight list text was missing
  from comparisons. At `4b537a3` the checks include list items and
  handle standalone bullet markers at page boundaries. Dropping a
  list item fails.
- **AUD-PDF-SOURCE-01 · Medium · addressed.** A tracked symlink could
  render different text at the same revision. At `4b537a3` inputs
  must be regular Git blobs. The reviewer reproduced rejection of
  both a source symlink and a redirected output directory.
- **AUD-PDF-LINK-01 · Low · addressed.** At `fc705ba` an ignored local
  alias could make a nonexistent source link appear valid. Lines
  62–66 now normalize the Git path without resolving local aliases.
  Repeating the alias substitution failed as intended.

On Linux with CPython 3.12.14, Pandoc 3.1.11.1 and WeasyPrint 66.0,
the reviewer checked the 18-page draft and a 23-page trial rendered
from lesson commit `7e895fac1e2d8c71ef6286f043619f7be5c758e5`.
Poppler checks covered all 20 headings and contents numbers, 119
nonempty shell lines and 76 distinct target URLs. Five font subsets
were embedded. The cover and I.17 received visual checks.

All five builder tests, actionlint 1.7.9 and local links passed.
The reviewer checked action pins and upload settings without running
hosted CI. The draft does not establish release readiness or rights.

Owner adjudication pending. No new release or licensing decision.
