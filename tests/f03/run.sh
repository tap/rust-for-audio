#!/bin/bash
set -euo pipefail
if [[ $# != 1 || -v CI ]]; then
    echo 'Local replay: bash tests/f03/run.sh /absolute/path/to/llvm-19' >&2
    exit 2
fi
umask 077
root=$(realpath "$1")
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f03.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp "$here/probe.cpp" .
ln -s "$root/lib/libclang-cpp.so.19.1" .
ln -s /usr/lib/x86_64-linux-gnu/libLLVM.so.19.1 .
sha256sum --check <<'PINS'
0108c687d2f500d77687984c46c9fad663782603f5c623e3c14224c155b4fd21  libclang-cpp.so.19.1
3523f50f635d2a1ea47518a392451f2854b92823ceaf1345fb806099dd1a3b8a  libLLVM.so.19.1
PINS
env -i PATH=/usr/bin:/bin TMPDIR="$work" g++ -std=c++17 -march=x86-64 -O0 \
    -Wall -Wextra -Werror -isystem "$root/include" probe.cpp \
    ./libclang-cpp.so.19.1 ./libLLVM.so.19.1 -o probe
sha256sum "$here/run.sh" probe.cpp probe
if [[ ${TRACE:-0} == 1 ]]; then
    env -i PATH=/usr/bin:/bin strace -qq -f -o calls -E LD_LIBRARY_PATH="$work" \
        -e trace=%process,%file,mmap,mprotect,pkey_mprotect,memfd_create,write ./probe
    awk '
      /write\(1, "F03 begin/ { start++ }
      start && /(execve(at)?|clone3?|fork|open(at2?)?|creat|memfd_create)\(|PROT_EXEC/ { print; bad++ }
      END { if (start != 1 || bad) exit 1 }
    ' calls
    echo "F03 trace checks passed"
else
    env -i LD_LIBRARY_PATH="$work" ./probe
fi
