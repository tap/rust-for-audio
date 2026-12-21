#!/bin/bash
# Only for local replay with an authorized Catenae clone on Debian 13.
set -euo pipefail
sanitize=false
if [[ ${1:-} == --sanitize ]]; then
    sanitize=true
    shift
fi
if [[ $# != 1 || -v CI ]]; then
    echo 'Local use only. Run bash tests/f02/run.sh [--sanitize] /path/to/authorized-clone' >&2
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
rust_libraries=(-l stdc++)
if "$sanitize"; then
    ulimit -c 0
    unset LD_PRELOAD LD_LIBRARY_PATH LSAN_OPTIONS
    export ASAN_OPTIONS=halt_on_error=1:detect_leaks=1
    export UBSAN_OPTIONS=halt_on_error=1
    flags+=(-fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all)
    # rustc links the native archive first. Resolve its sanitizer references
    # before libstdc++ so libasan is the first dynamic dependency.
    rust_libraries=(-l asan -l ubsan -l stdc++)
fi

run_checked() {
    if "$sanitize"; then
        readelf -d "$1" > "$1.dynamic"
        grep '(NEEDED)' "$1.dynamic" > "$1.needed"
        head -n 1 "$1.needed" | grep -Fq '[libasan.so.8]'
        grep -Fq '[libubsan.so.1]' "$1.needed"
        nm -Du "$1" > "$1.imports"
        grep -q ' U __asan_report_' "$1.imports"
        grep -q ' U __ubsan_handle_' "$1.imports"
        if ! "./$1" > "$1.out" 2> "$1.err" || [[ -s "$1.err" ]]; then
            echo "Sanitized $1 failed or emitted diagnostics" >&2
            exit 1
        fi
    else
        "./$1" > "$1.out"
    fi
    grep -Fx "$2" "$1.out"
}

cp "$here/bridge.cpp" .
g++ "${flags[@]}" -DDIRECT_CONTROL bridge.cpp build/check_failed_trap.cpp -o direct
run_checked direct 'Direct gain and delay controls passed'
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
"${rust[@]}" -L native=. -l static=f02 "${rust_libraries[@]}" -o caller
run_checked caller 'F02 passed with 13 initializations, 13 drops and 23 calls'
sha256sum bridge.cpp owner.rs direct caller

# Rebuild and relink a wrong native implementation. The Rust oracle must notice.
sed 's/Gain{\.5f, 0}/Gain{.25f, 0}/g' bridge.cpp > changed.cpp
g++ "${flags[@]}" -c changed.cpp -o changed.o
ar rcs libwrong.a changed.o trap.o
"${rust[@]}" -L native=. -l static=wrong "${rust_libraries[@]}" -o wrong
# An unrelated Rust panic can also return 101. Require the first +1/2
# impulse comparison in isolated(), with the mutated and predicted samples.
run_assertion() {
    local status=0
    "./$1" > "$1.log" 2>&1 || status=$?
    test "$status" = 101
    grep -Fxq 'assertion `left == right` failed' "$1.log"
    if grep -Eq 'Sanitizer|runtime error:' "$1.log"; then exit 1; fi
}

gain_mismatch() {
    grep -Fq 'panicked at owner.rs:106:5:' "$1" &&
        grep -Fxq '  left: [0.0, 0.0, 0.125]' "$1" &&
        grep -Fxq ' right: [0.0, 0.0, 0.25]' "$1"
}

run_assertion wrong
gain_mismatch wrong.log
echo 'Wrong native gain rejected'

# In the private copy, break an earlier count assertion with the same
# quarter-gain archive. Verify the fault and reject it as gain evidence.
sed -i '170s/\[0, 0, 0\]/[1, 0, 0]/' owner.rs
"${rust[@]}" -L native=. -l static=wrong "${rust_libraries[@]}" -o unrelated
run_assertion unrelated
grep -Fq 'panicked at owner.rs:170:5:' unrelated.log
grep -Fxq '  left: [0, 0, 0]' unrelated.log
grep -Fxq ' right: [1, 0, 0]' unrelated.log
if gain_mismatch unrelated.log; then exit 1; fi
echo 'Unrelated assertion rejected as gain evidence'
sha256sum wrong unrelated
if "$sanitize"; then
    sha256sum bridge.o trap.o libf02.a
fi

# Restore the unchanged Rust input after the disposable count mutation.
cp "$here/owner.rs" "$here/restart.rs" .
restart=("${rust[@]}" --cfg f05_restart -L native=. -l static=f02 "${rust_libraries[@]}")
"${restart[@]}" -o restarted
run_checked restarted 'Confined restart passed with 6 initializations, 6 drops and 13 calls'
"${restart[@]}" --cfg retain_history -o retained
run_assertion retained
grep -Fq 'panicked at restart.rs:87:5:' retained.log
grep -Fxq '  left: [0.25, -0.125, 0.0]' retained.log
grep -Fxq ' right: [0.0, 0.0, 0.0]' retained.log
echo 'Retained probe history rejected'
sha256sum restart.rs restarted retained
