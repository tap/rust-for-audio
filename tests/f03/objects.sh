#!/bin/bash
set -euo pipefail
if [[ $# != 1 || -v CI ]]; then
    echo 'Local replay: bash tests/f03/objects.sh /absolute/path/to/llvm-19' >&2
    exit 2
fi
umask 077
root=$(realpath "$1")
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f03-objects.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp "$here"/{probe,emit,inspect}.cpp .
ln -s "$root/lib/libclang-cpp.so.19.1" .
ln -s /usr/lib/x86_64-linux-gnu/libLLVM.so.19.1 .
sha256sum --check <<'PINS'
0108c687d2f500d77687984c46c9fad663782603f5c623e3c14224c155b4fd21  libclang-cpp.so.19.1
3523f50f635d2a1ea47518a392451f2854b92823ceaf1345fb806099dd1a3b8a  libLLVM.so.19.1
02477565967d8f7eabd06b6e39a87b5db291a4776b611edba9c1508575ab8e3f  probe.cpp
06275e616ca2b721482aeb564260489be3fdc6d5f86836b4a78e96485845f060  /usr/bin/prlimit
6ca1891dfc0b05d7680770c2884c0391b92467c7bb6500a5c84677e6481739f1  /usr/bin/timeout
PINS

# Preserve the definition-only replay exactly. Omit its ORC code and main.
awk '/^void testLimits\(\) \{/ {print "} // namespace"; found=1; exit}
     {print} END {if (!found) exit 1}' probe.cpp >frontend.inc
env -i PATH=/usr/bin:/bin TMPDIR="$work" g++ -std=c++17 -march=x86-64 -O0 \
    -Wall -Wextra -Werror -isystem "$root/include" emit.cpp inspect.cpp \
    ./libclang-cpp.so.19.1 ./libLLVM.so.19.1 -o objects
sha256sum "$here/objects.sh" emit.cpp inspect.cpp objects
status=0
env -i LD_LIBRARY_PATH="$work" /usr/bin/timeout -s KILL 10 \
    /usr/bin/prlimit --as=536870912 --cpu=5 --fsize=8192 --core=0 -- ./objects \
    </dev/null >stdout 2>stderr || status=$?
cat stderr >&2
cat stdout
if [[ $status != 0 ]]; then exit "$status"; fi
[[ ! -s stderr ]]
grep -Fxq 'F03 object checks passed' stdout
