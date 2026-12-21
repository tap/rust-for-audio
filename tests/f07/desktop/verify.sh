#!/usr/bin/env bash
# Start from tests/f07/desktop after dependency setup. No device or display.
set -euo pipefail
umask 077
work=$(mktemp -d)
work=$(cd "$work" && pwd -P)
trap 'rm -rf -- "$work"' EXIT
export XDG_DATA_HOME="$work/data" XDG_CONFIG_HOME="$work/config"
export XDG_CACHE_HOME="$work/cache" XDG_STATE_HOME="$work/state"
cargo install --debug --offline --locked --path . --root "$work/install"
mkdir "$work/empty"
cd "$work/empty"
# Bound the wait if mock IPC fails to reply.
binary="$work/install/bin/editor-check"
sha256sum "$binary"
timeout 30s "$binary" --verify-policy > "$work/result"
grep -Fx "F07 installed policy checks passed (mock IPC, no live WebKit)" "$work/result"
