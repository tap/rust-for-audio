# I.24–25 · Focused replay

Tested [library_check.py](../library_check.py) and its Rust inputs at
`e056a770b29f80ce3ce8ee8b86839fde31743aa6` on Debian 13.7 x86_64.
Used rustc 1.88.0 (6b00bc388), Cargo 1.88.0 (873a06493), Clippy 0.1.88,
rustfmt 1.8.0-stable and CPython 3.12.14. Only standard libraries and
local workspace packages were needed. See [Rust terms](https://github.com/rust-lang/rust/blob/1.88.0/COPYRIGHT)
and [CPython terms](https://docs.python.org/3.12/license.html).

From the repository root, with these tools already available, reproduce
the focused check in a fresh directory. This creates the I.07 fixture
and goes directly to the library step. The preceding lessons and the
capstone need separate coverage.

```bash
testdir=$(mktemp -d)
cargo +1.88.0 new --edition 2024 --offline --vcs none "$testdir/tone"
mkdir "$testdir/tone/out"
cp foundations/answers/render.rs "$testdir/tone/src/main.rs"
cp pilot/guide/writer.rs "$testdir/tone/src/writer.rs"
(cd "$testdir/tone" && cargo +1.88.0 run --offline)
PYTHONPATH=foundations python3 -c 'import sys, library_check as m
m.replay(m.Path(sys.argv[1]).resolve())' "$testdir/tone"
```

The run passed. [The lesson](../LIBRARY.md) gives the individual commands
and [the answers](LIBRARY.md) give the observed feature selections.

* The lock contained only `tone` and `tone_dsp`, both 0.1.0. Each of
  three manifest variants ran in debug and release with all four
  feature selections. Removing the root default alone reproduced the
  starter's two wrong selections. The answer fixed both. No frame
  changed across the 24 runs. The lock stayed byte-identical.
* The starter and an equality-only comparator each failed
  `tolerance_contract` with Cargo status 101 in both profiles. The
  answer passed the workspace unit test, two integration tests and the
  delay documentation test in both profiles. Formatting, workspace
  check, all-feature Clippy with warnings denied and rustdoc passed.
* The byte check matched the 44-byte header and all 960 PCM counts.
  The plot command and replay produced identical SVGs. Changing the
  delayed sample at frame 3 from 0.5 to 0.4 made the checker reject that
  frame. Repeating the plot command on an existing file failed safely.

During development, shortest round-trip binary32 printing lost precision
when read as binary64 in Python. The plot fixture
prints 17 fractional digits, enough for these eight exact values.
Independent review at `8a82f66` found that a strict inequality and
scaling by the actual magnitude both escaped the initial tests
(AUD-I25-BOUND-01). Added floor and next-float checks. The reviewer
confirmed both mutants fail in debug and release at `e056a77`.

These offline checks establish neither device timing nor allocator
behavior. Feature selection here covers a local host build only.
