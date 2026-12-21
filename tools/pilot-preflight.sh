#!/usr/bin/env bash
# Run from the checkout root. Only disposable programs enter the compilers.
set -eu
export CARGO_NET_OFFLINE=true RUSTUP_AUTO_INSTALL=0

stop_setup() {
    printf 'Setup blocked. %s\n' "$1" >&2
    exit 1
}

[[ -f rust-toolchain.toml && -f pilot/README.md ]] ||
    stop_setup "Open Bash at the repository root."
# A disposable target would mask the trial shell's output directory override.
if [[ -n ${CARGO_TARGET_DIR+x} ]]; then
    stop_setup "Run unset CARGO_TARGET_DIR in the trial shell and repeat the check."
fi
for tool in python3 rustup rustc cargo g++ mktemp cp mkdir; do
    command -v "$tool" >/dev/null || stop_setup "Missing $tool in PATH."
done
python3 -c 'import sys, wave; sys.exit(sys.version_info[:2] != (3, 12))' ||
    stop_setup "Select Python 3.12 with the wave module as python3."
python3 --version

# Check installed binaries before invoking any toolchain proxies.
for tool in rustc cargo rustfmt cargo-clippy; do
    rustup which --toolchain 1.88.0 "$tool" >/dev/null 2>&1 ||
        stop_setup "Prepare Rust 1.88.0 with rustfmt and clippy. Missing $tool."
done
for tool in rustc cargo; do
    version=$("$tool" --version) || stop_setup "Check the active $tool toolchain."
    printf '%s\n' "$version"
    [[ $version == "$tool 1.88.0 "* ]] ||
        stop_setup "Check PATH and Rust overrides. Expected $tool 1.88.0."
done

work=$(mktemp -d) || stop_setup "Check temporary directory permissions."
trap 'rm -rf -- "$work"' EXIT
export CARGO_TARGET_DIR="$work/target"
cargo new --quiet --offline --bin --edition 2024 --vcs none "$work/probe" &&
    cargo run --quiet --offline --manifest-path "$work/probe/Cargo.toml" >/dev/null ||
    stop_setup "Check Cargo, the linker and permission to run temporary programs."
rustc +1.88.0 --edition=2024 "$work/probe/src/main.rs" -o "$work/direct" &&
    "$work/direct" >/dev/null ||
    stop_setup "Use rustup's rustc for the pinned compiler command."

g++ -std=c++17 -x c++ - -o "$work/cpp" <<'CPP' || stop_setup "Check g++, C++17 headers and the linker."
#include <vector>
static_assert(__cplusplus >= 201703L);
int main() { return std::vector<int>{}.empty() ? 0 : 1; }
CPP
"$work/cpp" || stop_setup "Check the C++ runtime and temporary directory."
printf 'Setup passed. Start the pilot in this shell.\n'
