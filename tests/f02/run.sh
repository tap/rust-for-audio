#!/bin/bash
# Only for local replay with an authorized Catenae clone on Debian 13.
set -euo pipefail
if [[ $# != 1 || -v CI ]]; then
    echo 'Local use only. Run bash tests/f02/run.sh /path/to/authorized-clone' >&2
    exit 2
fi
pin=d98523026da5c09570cbcccb02450ed704ae1dd9
expected=f66a0b83bede647c74a1586db01ac69e29826c86eb4d750eac4ec978ba56092a
here=$(dirname "$(realpath "$0")")
clone=$(realpath "$1")
if [[ $(git --no-replace-objects -C "$clone" rev-parse HEAD) != "$pin" ]]; then
    echo 'Wrong Catenae pin' >&2
    exit 1
fi
umask 077
work=$(mktemp -d /tmp/f02.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
export TMPDIR="$work"
cd "$work"
git --no-replace-objects -C "$clone" -c tar.umask=0077 archive --format=tar "$pin" \
    scripts/amalgamate.py src include tools/config/config.h.in NOTICE.md > input.tar
echo "$expected  input.tar" | sha256sum --check
tar -xf input.tar
if [[ $(g++ -dumpfullversion) != 14.2.0 || $(g++ -dumpmachine) != x86_64-linux-gnu ]]; then
    echo 'Expected GCC 14.2.0 for x86_64-linux-gnu' >&2
    exit 1
fi
python3 -I scripts/amalgamate.py --out build --checks audit --flush-to-zero off
unset CPATH CPLUS_INCLUDE_PATH C_INCLUDE_PATH
flags=(-std=c++17 -march=x86-64 -O2 -fno-fast-math -ffp-contract=off -frounding-math -Ibuild/include -Wall -Wextra -Werror)
cp "$here/bridge.cpp" .
g++ "${flags[@]}" -DDIRECT_CONTROL bridge.cpp build/check_failed_trap.cpp -o direct
./direct
cp "$here/owner.rs" .
rust=(rustc +1.88.0 --edition=2024 -Dwarnings owner.rs)
rustc +1.88.0 -vV | grep -Fx 'host: x86_64-unknown-linux-gnu'
for trait in deny_transfer deny_sharing; do
    if "${rust[@]}" --cfg "$trait" --emit=metadata 2> "$trait.log"; then
        echo "Unexpected thread trait: $trait" >&2
        exit 1
    fi
    grep -q 'error\[E0277\]' "$trait.log"
    grep -q 'Owner' "$trait.log"
    if [[ "$trait" == deny_transfer ]]; then
        grep -q 'requires_send' "$trait.log"
    else
        grep -q 'requires_sync' "$trait.log"
    fi
done
if "${rust[@]}" -o missing 2> missing.log; then exit 1; fi
grep -q 'linking with' missing.log
grep -q 'f02_create' missing.log
g++ "${flags[@]}" -c build/check_failed_trap.cpp -o trap.o
g++ "${flags[@]}" -c bridge.cpp -o bridge.o
ar rcs libf02.a bridge.o trap.o
"${rust[@]}" -L native=. -l static=f02 -l stdc++ -o caller
./caller
sha256sum bridge.cpp owner.rs direct caller

# Rebuild and relink a wrong native implementation. The Rust oracle must notice.
sed 's/Gain{\.5f, 0}/Gain{.25f, 0}/g' bridge.cpp > changed.cpp
g++ "${flags[@]}" -c changed.cpp -o changed.o
ar rcs libwrong.a changed.o trap.o
"${rust[@]}" -L native=. -l static=wrong -l stdc++ -o wrong
if ./wrong > wrong.log 2>&1; then exit 1; fi
grep -q 'assertion .* failed' wrong.log
echo 'Wrong native gain rejected'
