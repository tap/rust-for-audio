#!/bin/bash
if [[ $# != 1 || -v CI ]]; then
    echo 'Local replay: bash tests/f03/finalization/run.sh /absolute/path/to/llvm-19' >&2
    exit 2
fi
set -euo pipefail
umask 077
root=$(realpath "$1")
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f03-finalization.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp "$here"/../{probe,emit,inspect}.cpp .
ln -s "$root/lib/libclang-cpp.so.19.1" .
ln -s /usr/lib/x86_64-linux-gnu/libLLVM.so.19.1 .
cp "$here/../relocation/fixup.cpp" .
sha256sum --check <<'PINS'
c5934655314c4f0463c6c836e1dfe8044d683f61b429d353d566cf9c74c1690a  fixup.cpp
0108c687d2f500d77687984c46c9fad663782603f5c623e3c14224c155b4fd21  libclang-cpp.so.19.1
3523f50f635d2a1ea47518a392451f2854b92823ceaf1345fb806099dd1a3b8a  libLLVM.so.19.1
02477565967d8f7eabd06b6e39a87b5db291a4776b611edba9c1508575ab8e3f  probe.cpp
3863b0b6ee09761016edef606983146849908ffe579972d9240dbd53c6d36244  emit.cpp
efffbffb6859404154f7ac11c54092cd18130a2d64790e949cabc74c89ab479c  inspect.cpp
06275e616ca2b721482aeb564260489be3fdc6d5f86836b4a78e96485845f060  /usr/bin/prlimit
6ca1891dfc0b05d7680770c2884c0391b92467c7bb6500a5c84677e6481739f1  /usr/bin/timeout
PINS
awk '/^void testLimits\(\) \{/ {print "} // namespace"; found=1; exit}
     {print} END {if (!found) exit 1}' probe.cpp >frontend.inc
# Keep all object checks, then send just the two verified objects to the data-only fixup check.
awk '/^int main/ {print "void refuseFinalization(llvm::StringRef, llvm::StringRef);"}
     {print}
     /^    inspectObjects\(first, second, helper\);$/ {print "    refuseFinalization(first, second);"; n++}
     END {if (n != 1) exit 1}' emit.cpp >driver.cpp
# Reuse only the verified graph checks and fixed predictions.
sed '1,2d; /^void test(LinkGraph/,$d' fixup.cpp >validator.inc
echo '} // namespace' >>validator.inc
cp "$here/deny.cpp" .
compiler=(env -i PATH=/usr/bin:/bin TMPDIR="$work" g++ -std=c++17 -march=x86-64 -O0
          -Wall -Wextra -Werror -isystem "$root/include")
"${compiler[@]}" -c driver.cpp inspect.cpp
build() {
    "${compiler[@]}" driver.o inspect.o "$1.cpp" \
        ./libclang-cpp.so.19.1 ./libLLVM.so.19.1 -o "$1"
}
run() {
    status=0
    env -i LD_LIBRARY_PATH="$work" /usr/bin/timeout -s KILL 10 \
        /usr/bin/prlimit --as=536870912 --cpu=5 --fsize=8192 --core=0 -- "./$1" \
        </dev/null >stdout 2>stderr || status=$?
}
build deny
sha256sum "$here/run.sh" driver.cpp validator.inc deny.cpp deny
run deny
cat stderr >&2
cat stdout
if [[ $status != 0 ]]; then exit "$status"; fi
[[ ! -s stderr ]]
# A zero exit (even the earlier object-only success) does not establish refusal after fixup.
complete() {
    local actual
    actual=$(sha256sum < "$1") || return 1
    [[ ${actual%% *} == 6b7898b87087f39e39554100200acd70db0b662356849e1fa65a2a7c4fbe1860 ]]
}
complete stdout
sed '/^g1 process/,$d' stdout > early
sed 's/^g2 process/g1 process/' stdout > repeated
sed '/^g2 denied/d' stdout > missing
if complete early || complete repeated || complete missing; then
    echo 'Unexpected transcript acceptance' >&2
    exit 1
fi
# Keep the JITDylib but assign the first object to its other live tracker.
sed 's/objects.add(trackers\[0\],/objects.add(dylibs[0]->getDefaultResourceTracker(),/' \
    deny.cpp >wrong.cpp
build wrong
run wrong
test "$status" = 1
echo 'F03 relocation mismatch: wrong tracker' >expected
cmp expected stderr
cmp early stdout
echo 'F03 finalization transcript and wrong-tracker refusal verified'
