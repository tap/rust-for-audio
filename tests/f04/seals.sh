#!/bin/bash
# Local data-only Linux fixture. Do not install or distribute the binaries.
set -euo pipefail
if [[ $# != 0 || -v CI ]]; then
    echo 'Local replay only: bash tests/f04/seals.sh' >&2
    exit 2
fi
export LC_ALL=C
umask 077
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f04-seals.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp "$here/seals.c" .
build() {
    env -i PATH=/usr/bin:/bin TMPDIR="$work" gcc -std=c17 -O2 -Wpedantic \
        -Wall -Wextra -Werror -Wl,-z,now "$1.c" -o "$1"
}
build seals
env -i ./seals >out 2>err
test ! -s err
echo 'F04 data only: live writer detected, final seals verified, reader released' >expected
cmp expected out
cat out

reject() {
    local status=0
    build "$1"
    env -i "./$1" >out 2>err || status=$?
    test "$status" = 1
    test ! -s out
    echo "F04 seal check failed: $2" >expected
    cmp expected err
}
sed '/"remove last writer"/d' seals.c >retained.c
reject retained 'writer still busy'
# An invalid seal argument with the same writer still present must fail differently.
sed 's/F_ADD_SEALS, final)/F_ADD_SEALS, final | 0x40000000)/' retained.c >invalid.c
reject invalid 'unexpected seal error'
sed 's/int final = F_SEAL_WRITE | /int final = /' seals.c >weak.c
reject weak 'verify all final seals'
echo 'F04 retained writer and incomplete seal rejected'
sha256sum "$here/seals.sh" seals.c seals retained invalid weak
