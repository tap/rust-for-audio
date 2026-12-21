# Worked answers · I.01–04

Use these after attempting [the tasks](../README.md). Review both the
source and the output. A constant string could reproduce the numbers
without computing any gain.

**I.01–02.** Cargo creates `tone/src/main.rs`. Its directory is under
`$LAB`. The binary target name comes from the package name `tone` in
`Cargo.toml`. The wrong name `tones` fails before any Rust expression
runs. Restoring `--bin tone` selects the generated entry point.

**S · [sample.rs](sample.rs).** At π/2 the mathematical sine is +1.
The starter scales it to +0.25 FS. Doubling the multiplier to 0.5 yields
`0.500000`. Halving it instead prints `0.125000`. The formatting rounds
the displayed number. Equal printed lines need not imply identical
floating-point bits.

**G · [gain.rs](gain.rs).** Reassignment requires a mutable outer binding.
An immutable inner binding can still hide it. After the minimal repair,
the inner gain uses the negative of the outer value. In the transfer
task the probe also scales that negative value by ½.

| Print | Repaired gain | Repaired sample (FS) | Task G gain | Task G sample (FS) |
|---|---:|---:|---:|---:|
| dry | 1 | 0.250000 | 1 | 0.250000 |
| probe | −½ | −0.125000 | −⅛ | −0.031250 |
| wet | ½ | 0.125000 | ¼ | 0.062500 |

Changing only the outer gain leaves a probe of −0.062500 FS. That
distinguishes the two edits even when the wet line is correct. Trace
the inner name back to its initializer and the wet name back to the
outer assignment.
