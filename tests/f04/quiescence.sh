#!/bin/bash
# Local data-only check. Temporary binaries stay private.
set -euo pipefail
if [[ $# != 0 || -v CI ]]; then
    echo 'Local replay only: bash tests/f04/quiescence.sh' >&2
    exit 2
fi
export LC_ALL=C
umask 077
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f04-quiescence.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp "$here/quiescence.c" .

build() {
    env -i PATH=/usr/bin:/bin TMPDIR="$work" gcc -std=c17 -O2 -Wpedantic \
        -Wall -Wextra -Werror -pthread -Wl,-z,now "$1.c" -o "$1"
}
check() {
    local status=0
    env -i /usr/bin/timeout -k 1 5 "./$1" >out 2>err || status=$?
    test "$status" = "$2"
    cmp expected-out out
    cmp expected-err err
}

build quiescence
echo 'F04 joined and released B=29 then A=17 after stop' >expected-out
: >expected-err
for i in {1..20}; do check quiescence 0; done
cat out

: >expected-out
sed 's/prepare(&b, 29)/prepare(\&b, 17)/' quiescence.c >duplicate.c
build duplicate
echo 'quiescence failed: wrong generation' >expected-err
check duplicate 1
sed '/"destroy order"/d' quiescence.c >skip.c
build skip
echo 'quiescence failed: finalize order' >expected-err
check skip 1
echo 'F04 duplicate generation and skipped destruction rejected'
sha256sum "$here/quiescence.sh" quiescence.c quiescence duplicate skip
