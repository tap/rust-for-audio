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
printf '%s\n' 'released 29' 'released 17' 'F04 stop complete' >expected-out
: >expected-err
for i in {1..20}; do check quiescence 0; done
cat out

reject() {
    build "$1"
    : >expected-out
    echo "quiescence failed: $2" >expected-err
    check "$1" 1
}
sed 's/prepare(&b, 29)/prepare(\&b, 17)/' quiescence.c >duplicate.c
reject duplicate 'duplicate identity'
sed '/retire(&selected, NULL)/a\    int saved = a.fd; a.fd = b.fd; b.fd = saved;' \
    quiescence.c >swapped.c
reject swapped 'wrong file'
sed 's/drain(&b, 29)/drain(\&b, 17)/' quiescence.c >stale.c
reject stale 'join order'
sed '/prepare(&b, 29)/a\    b.state->view = a.page;' quiescence.c >misbound.c
reject misbound 'reader bytes'
sed '/"destroy order"/d' quiescence.c >skip.c
reject skip 'finalize order'
echo 'F04 five invalid variants rejected'
sha256sum "$here/quiescence.sh" quiescence.c quiescence duplicate swapped stale misbound skip
