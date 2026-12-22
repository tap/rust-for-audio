#!/bin/bash
set -euo pipefail
if [[ $# != 0 || -v CI ]]; then
    echo 'Local replay only: bash tests/f04/caller.sh' >&2
    exit 2
fi
umask 077
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f04-caller.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp "$here"/{caller.c,entry.c,entry.h} .
env -i PATH=/usr/bin:/bin TMPDIR="$work" gcc -std=c17 -O2 -Wall -Wextra -Werror \
    -static -Wl,-z,noexecstack -march=x86-64 -mfpmath=sse -fno-lto \
    -fno-fast-math -frounding-math -ffp-contract=off -fno-builtin-fmaf \
    caller.c entry.c -lm -o caller
sha256sum "$here/caller.sh" caller.c entry.c entry.h caller
readelf -lW caller | awk '
    /INTERP|DYNAMIC/ {bad++}
    /GNU_STACK/ && $7 == "RW" {stack++}
    END {if (bad || stack != 1) exit 1}'
for name in gain_first offset_first product_delta; do
    ops=$(objdump -d --no-show-raw-insn --disassemble="$name" caller |
          awk '$2 ~ /^(mulss|addss|subss)$/ {print $2}' | paste -sd, -)
    echo "$name $ops"
    case "$name $ops" in
        'gain_first mulss,addss'|'offset_first addss,mulss'|'product_delta mulss,subss') ;;
        *) exit 1 ;;
    esac
done
# A zero status alone cannot demonstrate that the dispatcher ran.
echo 'MXCSR=00001f80 static entries=3ec00000,3ea00000 separate=00000000 fused=b2800000' >expected
run_checked() {
    env -i "$@" </dev/null >observed 2>errors || return 1
    [[ ! -s errors ]] && cmp -s expected observed
}
if run_checked /usr/bin/true || run_checked /usr/bin/echo unrelated; then
    echo "Accepted missing or unrelated completion record" >&2
    exit 1
fi
run_checked ./caller
cat observed
