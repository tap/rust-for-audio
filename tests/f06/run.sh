#!/usr/bin/env bash
# From the repository root, on x86_64-unknown-linux-gnu.
set -euo pipefail
export LC_ALL=C
if (( $# > 1 )) || [[ $# == 1 && $1 != --check ]]; then
    echo 'usage: bash tests/f06/run.sh [--check]' >&2
    exit 1
fi
rustc -Vv
clippy-driver -V
rustfmt --version
objdump --version | sed -n 1p
[[ $(rustc -V) == "rustc 1.88.0 (6b00bc388 2025-06-23)" ]]
[[ $(rustc -vV | awk '/^host:/ {print $2}') == x86_64-unknown-linux-gnu ]]
mkdir -p target/f06
out=$(mktemp -d target/f06/run.XXXXXXXX)
echo "Artifacts: $out"
src=tests/f06/budget.rs
flags=(--edition 2024 -D warnings)
rustfmt --edition 2024 --check "$src"
clippy-driver "${flags[@]}" --emit=metadata "$src" -o "$out/main.rmeta"
clippy-driver "${flags[@]}" --test --emit=metadata "$src" -o "$out/test.rmeta"
rustc "${flags[@]}" --test "$src" -o "$out/check"
"$out/check"
rustc "${flags[@]}" -O --test "$src" -o "$out/check-opt"
"$out/check-opt"
rustc "${flags[@]}" -O "$src" -o "$out/budget"
objdump -dC --no-show-raw-insn "$out/budget" |
    sed -n '/<budget::callback>:/,/^$/p' > "$out/callback.asm"
# Fail if the optimized callback ceases to be a leaf on this build.
awk '
/<budget::callback>:/ { found++ }
$2 == "mulss" { mul++ }
$2 == "ret" { ret++ }
$2 ~ /^(call|syscall)/ || ($2 ~ /^j/ && $4 !~ /^<budget::callback[+>]/) { bad++ }
END { exit (found != 1 || !mul || !ret || bad) }
' "$out/callback.asm"
sha256sum tests/f06/{budget.rs,checks.rs,run.sh} "$out"/{budget,callback.asm} |
    tee "$out/SHA256SUMS"
if [[ ${1:-} == --check ]]; then
    echo 'Deterministic checks only. No timing observation.'
    exit 0
fi
status=0
"$out/budget" > "$out/observation.txt" || status=$?
cat "$out/observation.txt"
sha256sum "$out/observation.txt" | tee -a "$out/SHA256SUMS"
exit "$status"
