# Which behavior belongs to the library?

Continue [I.21–23](EFFECTS.md) in Bash in `$LAB/tone`. Keep `$PACKET`,
`src/writer.rs`, `src/pcm.rs` and the WAV files. Save your work elsewhere
first. This step replaces the manifest and binary entry point and
deliberately regenerates the lockfile. Start with no `dsp/` directory.
We still need only Rust 1.88.0 and Python 3.12 after setup.

## I.24 · Can a consumer really switch a feature off?

Keep the I.21 delay and I.18 filter in a reusable library. Can two
clients ask for different meters and still hear the same samples?
Here we measure the results offline.

A **crate** is a Rust compilation unit. The `tone` binary crate starts
at `src/main.rs`. Recall `mod writer;` from I.07 and `mod pcm;` from
I.15. Each declares a child module, here loaded from its sibling file.
Removing the declaration leaves the file on disk and takes it out of
that crate. A Rust module gives names a scope and a privacy boundary.
Unlike a C++ header, its contents are not pasted into each caller.

The new [library root](library/dsp/src/lib.rs) is `dsp/src/lib.rs`.
Read its first declarations. The `delay` and `pole` modules are private
by default. In [delay.rs](library/dsp/src/delay.rs), `pub struct` makes
the type public, but its fields stay private. The public constructor
starts a silent line and the public method advances it. `pub use`
re-exports the type at the crate root. An external caller can name
`tone_dsp::Delay` without access to `tone_dsp::delay` or `cells`.
Inside that library, a path beginning with `crate::` starts at its own
root. Revisit [pcm.rs](pcm.rs). Which two public functions could
`main` use? Why is the header builder private?

A **workspace** groups packages under one lockfile and build directory.
Inspect [the new root manifest](library/Cargo.toml). The root remains
a package. Its workspace lists the `dsp` directory as a member.
`resolver = "3"` selects the edition 2024 dependency resolver.
The dependency table gives a path relative to this manifest.
Membership alone would not let `tone` import the library.
`cp -R` copies the supplied directory tree. Run once.

```bash
cp -R "$PACKET/library/dsp" dsp
cp "$PACKET/library/Cargo.toml" Cargo.toml
cp "$PACKET/library/main.rs" src/main.rs
cargo +1.88.0 generate-lockfile --offline
cat Cargo.lock
```

Expect only `tone` and `tone_dsp`, both 0.1.0. From now on `--frozen`
combines `--locked` with `--offline`. Select a package with `-p`.
Read [the new entry point](library/main.rs). Braces group three
imports. `enumerate()` adds a zero-based index to each iterator item.
At frame zero, send a 0.5 FS pulse through the delay and pole in
parallel, then seven zeros. The output columns are frame, delayed
signal and filtered signal. `{:.17}` prints 17 fractional digits.
The delay should peak at frame 3. The pole should start at 0.125 FS.

[The library manifest](library/dsp/Cargo.toml) declares features,
named build options. Its default set contains `peak`. The root
package's `monitor` feature forwards `tone_dsp/peak`. The `stats`
feature requests `tone_dsp/energy`. Here energy is a sum of squares,
in FS squared. `levels` returns two optional readings. Its peak
calculation uses `fold` to carry a running value. Starting at zero,
`f32::max` keeps the larger of that value and the next magnitude.
`cfg!(feature = "peak")` produces a compile-time Boolean **in this
crate**. Both branches still type-check. In contrast, `#[cfg(test)]`
on the [pole test module](library/dsp/src/pole.rs) removes the whole
module outside a test build of that crate.

`--no-default-features` suppresses the selected package's defaults.
`--features stats` adds its `stats` feature. The tree command uses
`-f` to show each package (`{p}`) with its enabled features (`{f}`).

**Task J.** Predict the first line of each run. The table gives
the requested results. Run all four and locate the mismatch.

| Selection for tone | Peak | Energy |
|---|---|---|
| default | 0.5 | absent |
| no defaults | absent | absent |
| no defaults plus stats | absent | 0.25 |
| defaults plus stats | 0.5 | 0.25 |

```bash
cargo +1.88.0 run --frozen -p tone
cargo +1.88.0 run --frozen -p tone --no-default-features
cargo +1.88.0 run --frozen -p tone --no-default-features --features stats
cargo +1.88.0 run --frozen -p tone --features stats
cargo +1.88.0 tree --frozen -p tone -f '{p} {f}' --no-default-features
```

Inspect the requested features on the dependency edge. Disabling
defaults for the selected package leaves its dependency's defaults
intact. The manifest key `default-features` on an individual
dependency controls that request. Change only that dependency in
`Cargo.toml` to satisfy every row. Repeat the commands and run the
checker. It also compares all eight frames in each configuration.

```bash
python3 "$PACKET/library_check.py" features
```

Features are additive here. If two normal dependencies in the same
host build request different features of the same library version,
Cargo generally builds their union. Suppressing a default on one
edge cannot veto another request. Inspect the actual feature graph
before drawing conclusions about a minimal build. Unlike setting
different C++ macros in different translation units, the two callers
can receive the same enabled implementation.

## I.25 · Would this test catch a broken filter?

Keep the corrected manifest. The delay copies stored values, so we
can compare them exactly. For a non-dyadic input such as 0.4 FS,
rounding can affect a filter trace. For this short test accept finite
output `a` and finite prediction `b` when

**|a − b| ≤ 10⁻⁷ FS + 10⁻⁶ × |b|.**

The absolute term gives a floor near silence. The relative term scales
with the prediction. At 0.5 FS the allowance is 0.0000006 FS.
This budget fits the few binary32 operations here. It does not
establish a bound for a long feedback network. Keep exact checks for
frame positions, integer counts and bit-preserving transfers.

Read the [unit test](library/dsp/src/pole.rs). `#[test]` registers
a function with Rust's test harness. `super::Pole` names the enclosing
module's type. As a child the test can inspect its private state.
`assert_eq!` compares two values and reports both on failure.
`assert!` requires a true condition. Either can panic in release
builds too. A panic fails an ordinary test. A printed diagnostic
alone does not fail it.

[The delay](library/dsp/src/delay.rs) uses `///` to document an item.
The fenced Rust example becomes a documentation test. The `//!`
comment in the library root instead describes the containing crate.
An **integration test** under `dsp/tests/` compiles as another crate.
Like the application it sees only the library's public interface.

**Task X.** Inspect [response.rs](library/response.rs). A 0.4 FS
impulse predicts 0.1 FS at the pole, then three quarters of the
previous output at each frame. The supplied comparator also accepts
a spurious 0.0001 FS at silence. Predict which test fails.

```bash
mkdir dsp/tests
cp "$PACKET/library/response.rs" dsp/tests/response.rs
cargo +1.88.0 test --frozen -p tone_dsp --test response
```

Expect `tolerance_contract` to fail. Read the assertion location and
check the input values against the budget. Isolate the failure with
a test-name filter. A backtrace shows how the panic was reached.

```bash
RUST_BACKTRACE=1 cargo +1.88.0 test --frozen -p tone_dsp tolerance_contract
```

Replace **only** `close` with the stated predicate using binary32
arithmetic. `is_finite()` excludes NaN and both infinities. Combine
conditions with short-circuit AND, `&&`. `1e-7` denotes ten to the
power −7. Check equality at the floor and the next float above it.
Repeat both tests. Then check the entire workspace and its docs.

```bash
cargo +1.88.0 fmt --all -- --check
cargo +1.88.0 check --frozen --workspace --all-targets
cargo +1.88.0 clippy --frozen --workspace --all-targets --all-features \
  -- -D warnings
cargo +1.88.0 test --frozen --workspace
cargo +1.88.0 test --frozen --workspace --release
cargo +1.88.0 doc --frozen -p tone_dsp --no-deps
```

The final backslash on the first Clippy line continues the shell
command. The standalone `--` forwards remaining arguments to the tool.
If formatting fails, run `cargo +1.88.0 fmt --all` to apply the
suggested edits. Review Clippy diagnostics before changing the code.
`-D warnings` makes warnings fatal.
Look for the unit test, both integration tests and the delay example
in both profiles. Open `target/doc/tone_dsp/index.html` locally.

Reopen the [I.15 byte contract](pcm.rs). The header contains a
little-endian 32-bit payload length at offset 40. For I.07 that is
960 × 2 = 1,920 bytes. A pair after the 44-byte header encodes each
signed count, low byte first. The first three counts are 0, 2,048
and 0, so the first six payload bytes are 00 00 00 08 00 00 in hex.
The [independent Python check](library_check.py) compares the whole
header and every pair, including the last gated zero.
Start with no `response.txt` or `out/impulse.svg`. The shell's `>`
can overwrite an existing file. The plotter refuses an existing SVG.

```bash
python3 "$PACKET/library_check.py" bytes
cargo +1.88.0 run --frozen -p tone > response.txt
python3 "$PACKET/library_check.py" plot < response.txt
```

Open `out/impulse.svg` locally. Squares show the delay, circles
the pole. The plotter first verifies the readings and both traces,
including frame 3 where the delay is 0.5 FS and the pole 0.052734375 FS.
These eight predictions are exactly representable. What would a
one-frame timing error look like even with an unchanged peak?

Compare the [worked answers](answers/LIBRARY.md). Keep the workspace
and both tests for the [I.26 offline synthesizer](CAPSTONE.md).

[Modules and privacy](https://doc.rust-lang.org/1.88.0/reference/visibility-and-privacy.html)
· [Workspace](https://doc.rust-lang.org/cargo/reference/workspaces.html)
· [Feature unification](https://doc.rust-lang.org/cargo/reference/features.html#feature-unification)
· [Conditional compilation](https://doc.rust-lang.org/1.88.0/reference/conditional-compilation.html)
· [Test layout](https://doc.rust-lang.org/1.88.0/book/ch11-03-test-organization.html)
· [Documentation tests](https://doc.rust-lang.org/1.88.0/rustdoc/write-documentation/documentation-tests.html)
