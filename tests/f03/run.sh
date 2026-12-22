#!/bin/bash
set -euo pipefail
if [[ $# != 1 || -v CI ]]; then
    echo 'Local replay: bash tests/f03/run.sh /absolute/path/to/llvm-19' >&2
    exit 2
fi
case "${LIMITS:-0}:${TRACE:-0}:${LOADER:-0}:${INPUTS:-0}" in
    0:0:0:0|0:1:0:0|1:0:0:0|0:0:1:0|0:0:0:1) ;;
    *) echo 'Use LIMITS=1, TRACE=1, LOADER=1 or INPUTS=1 separately' >&2; exit 2 ;;
esac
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
if [[ ${LIMITS:-0} == 1 || ${LOADER:-0} == 1 || ${INPUTS:-0} == 1 ]]; then
    sha256sum --check <<'PINS'
02477565967d8f7eabd06b6e39a87b5db291a4776b611edba9c1508575ab8e3f  probe.cpp
06275e616ca2b721482aeb564260489be3fdc6d5f86836b4a78e96485845f060  /usr/bin/prlimit
PINS
fi
env -i PATH=/usr/bin:/bin TMPDIR="$work" g++ -std=c++17 -march=x86-64 -O0 \
    -Wall -Wextra -Werror -isystem "$root/include" probe.cpp \
    ./libclang-cpp.so.19.1 ./libLLVM.so.19.1 -o probe
sha256sum "$here/run.sh" probe.cpp probe
if [[ ${LIMITS:-0} == 1 || ${LOADER:-0} == 1 || ${INPUTS:-0} == 1 ]]; then
    sha256sum --check <<'PINS'
57c35b1c3767e50da029f877b4071db93821fadda38787bc1c6fa64efb800e8f  probe
PINS
    sha256sum "$here/limits.py" "$(command -v python)"
    if [[ ${INPUTS:-0} == 1 ]]; then
        sha256sum --check <<'PINS'
3b254851562cb06066233ca56aff98bc55fae0a25a05fb9efeef9aa9b9b2dcff  /etc/ld.so.cache
69f88291a4e47f258b8e32b089c919a247509f063ef3d6afe5389939051102b3  /usr/bin/strace
6ca1891dfc0b05d7680770c2884c0391b92467c7bb6500a5c84677e6481739f1  /usr/bin/timeout
PINS
        sha256sum "$here/inputs.py" "$here/loader.py" "$here/trace_check.py"
        env -i "$(command -v python)" -ISB "$here/inputs.py" "$root"
    elif [[ ${LOADER:-0} == 1 ]]; then
        sha256sum "$here/loader.py"
        env -i "$(command -v python)" -ISB "$here/loader.py" "$root"
    else
        env -i "$(command -v python)" -ISB "$here/limits.py"
    fi
elif [[ ${TRACE:-0} == 1 ]]; then
    env -i PATH=/usr/bin:/bin strace -q -f -xx -s 8192 -o calls -E LD_LIBRARY_PATH="$work" \
        -e trace=%process,%file,mmap,mprotect,pkey_mprotect,memfd_create,write ./probe
    env -i "$(command -v python)" -ISB "$here/trace_check.py" <calls
else
    env -i LD_LIBRARY_PATH="$work" ./probe
fi
