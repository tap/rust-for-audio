#!/bin/bash
# Only for local replay with an authorized Catenae clone on Debian 13.
set -euo pipefail
if [[ $# != 1 || -v CI ]]; then
    echo 'Local use only. Run bash tests/f01/run.sh /path/to/authorized-clone' >&2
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
work=$(mktemp -d /tmp/f01.XXXXXXXX)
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
cp -- "$here/native.cpp" native.cpp
flags=(-std=c++17 -march=x86-64 -O2 -fno-fast-math -ffp-contract=off -frounding-math -Ibuild/include)
g++ "${flags[@]}" -Wall -Wextra -Werror -MD -MF caller.d -c native.cpp -o caller.o
python3 -I - <<'PY'
from pathlib import Path
root = Path("build/include/catenae").resolve()
headers = [Path(p).resolve() for p in Path("caller.d").read_text().split()
           if "catenae" in Path(p).parts]
if not headers or any(not p.is_relative_to(root) for p in headers):
    raise SystemExit("Unverified Catenae header")
PY
g++ "${flags[@]}" -c build/catenae.cpp -o core.o
g++ "${flags[@]}" -Wall -Wextra -Werror caller.o core.o build/check_failed_trap.cpp -o native
sha256sum "$here/run.sh" native.cpp build/{catenae.cpp,include/catenae/config.h,check_failed_trap.cpp} native
objdump -d --disassemble=strict_site native > site.asm
awk '/mulss/ {mul=1} /subss/ && mul {ok=1} /v?fn?m(add|sub)/ {bad=1} END {exit (!ok || bad)}' site.asm
./native
ldd ./native | awk '/=> \// {print $3} /^[[:space:]]*\// {print $1}' | xargs sha256sum
