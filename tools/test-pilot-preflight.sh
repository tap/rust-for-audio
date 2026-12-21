#!/usr/bin/env bash
# Offline regression checks from the checkout root with pilot prerequisites installed.
set -eu
probe="$PWD/tools/pilot-preflight.sh"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch/temp files"
mkdir -p "$TMPDIR" "$scratch/checkout/pilot" "$scratch/bad-version" "$scratch/broken"
cp rust-toolchain.toml "$scratch/checkout/"
cd "$scratch/checkout"
touch pilot/README.md  # Deliberately omit every exercise, checker and answer.

expect_block() {
    local reason=$1
    shift
    local output
    if output=$(env "$@" bash "$probe" 2>&1); then
        printf 'Expected setup to stop for %s\n' "$reason" >&2
        exit 1
    fi
    [[ $output == *"Setup blocked."*"$reason"* ]] || { echo "$output" >&2; exit 1; }
}

expect_block "unset CARGO_TARGET_DIR" CARGO_TARGET_DIR=/dev/null/target
unset CARGO_TARGET_DIR
bash "$probe"
expect_block "Missing rustc" RUSTUP_HOME="$scratch/empty"
printf '#!/bin/sh\necho "rustc 1.88.1"\n' > "$scratch/bad-version/rustc"
chmod +x "$scratch/bad-version/rustc"
expect_block "Expected rustc 1.88.0" PATH="$scratch/bad-version:$PATH"
printf '#!/bin/sh\nexit 1\n' > "$scratch/broken/g++"
chmod +x "$scratch/broken/g++"
expect_block "C++17" PATH="$scratch/broken:$PATH"
cp "$scratch/broken/g++" "$scratch/broken/python3"
expect_block "Python 3.12" PATH="$scratch/broken:$PATH"
[[ -z $(ls -A "$TMPDIR") ]]
echo "Preflight controls passed."
