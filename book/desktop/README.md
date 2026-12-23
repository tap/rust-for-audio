# Fold · Tauri desktop lab

Start from [the browser workbench](../volume-3/desk/index.html).
In a browser, program and display occupy the same page. In a desktop
window the page could request work from a host with greater authority.
Give it one deliberately small question to ask. Does the host recognize
this file format?

## What crosses the boundary

In [the editor](../volume-3/desk/editor.js) follow `hello`. The string
`fold2/registry1` becomes a UTF-8 byte array. The webview awaits a
response to `check_schema`. A match changes a label. No frequency,
file path, score or compiler job crosses that boundary. The browser
can download a locally generated WAV or Rust file. The desktop page
disables those actions and keeps edits in memory. Copy the session
text before closing the window.

An earlier experiment used a different registry. Its token cannot
establish compatibility with Fold, where gains count eighths. The
[preparation script](prepare.py) copies just five reviewed page assets
and the pinned [F07 desktop host](../../tests/f07/desktop/README.md)
into a **new** directory. It checks the original host source digest,
changes the product identity, static token and asset inventory, and
keeps the existing command manifest, capability and navigation policy.
The negative test now sends the former editor's token. Changing a
positive test alone would miss an accidental compatibility alias.

## Build and test

Use x86-64 Linux, Python 3.12, Bash and the exact F07 development
prerequisites, including GTK 3 and WebKitGTK 4.1. This **separate**
workspace uses Rust 1.94.1, Tauri 2.13.1 and the F07 lock. Follow
[F07 preparation](../../tests/f07/desktop/README.md#replay-on-debian-13-amd64)
to fetch dependencies for that lock before going offline. Return to
the repository root. Use a trusted clean checkout and a private temp
directory. Preserve the directory until you finish inspecting the build.

If you staged III.01 in this shell, start at the `cd` line. The last
command returns you to the repository root for the lesson checks.

```bash
work=$(mktemp -d)
python3 book/desktop/prepare.py "$work/fold"
cd "$work/fold/desktop"
export CARGO_BUILD_JOBS=2 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
export XDG_DATA_HOME="$work/data" XDG_CONFIG_HOME="$work/config"
export XDG_CACHE_HOME="$work/cache" XDG_STATE_HOME="$work/state"
cargo +1.94.1 fmt --all -- --check
cargo +1.94.1 check --workspace --all-targets --frozen
cargo +1.94.1 clippy --workspace --all-targets --frozen -- -D warnings
cargo +1.94.1 test --workspace --frozen
cargo +1.94.1 build --frozen
cargo +1.94.1 run --frozen -- --verify-policy
cd -
```

Inspect the staged `src/main.rs`, `tauri.conf.json` and `build.rs`.
The binary retains the Cargo target name `editor-check`. The two
tests check the navigation predicate and generated command permissions.
A local editor request should succeed. A second webview, a remote
origin or an unauthorized command should fail before any resource
double runs. An old tag, empty body and JSON should fail in the handler.
A valid request should work again. The binary reports the mock
IPC check in the built binary.

## What a desktop tester still has to do

On a reviewed graphical host, launch the built application without
the policy flag. Look for **Desktop · matched**, change a gain, reject
a bad score, then inspect a second view and attempts to navigate.
Check the delivered origin, frame identity, effective capabilities,
focus order, disabled downloads and behavior after restart. The policy
tests supply their own URLs and run without a real webview. They
cannot establish how WebKit handles redirects, transport allocation,
session persistence or keyboard accessibility on that host.

Keep bundling and native device access off. The narrow positive call
does not qualify larger IPC messages, resource requests, additional
plugins or generated code. See the
[authority model](../../docs/ARCHITECTURE.md#authority-and-limits)
and [dependency inventory](../../tests/f07/desktop/README.md#evidence-and-limits).
