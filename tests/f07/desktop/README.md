# F07 · Local Tauri boundary

Can the bundled editor check a static schema tag while the same request
from a second webview fails? This Linux experiment embeds five original
assets and exposes one read-only application command. All edits and
synthetic data stay in the [page](../README.md). No project file, device,
graph, worker or compiler is accessible through this command.

## Scope of the checks

| Caller and request | Expected result | Evidence |
|---|---|---|
| Local `editor`, raw ASCII `schema1/registry1` | `matched` | Generated ACL and handler in Tauri's mock runtime |
| Local `other` with the same bytes, or `editor` from an HTTPS origin | ACL rejection | Same mock dispatcher |
| Local `editor`, request `record`, `open_file` or window-close command | ACL rejection | No grant, zero calls to the resource doubles |
| Local `editor`, wrong registry with equal length, 18 zero bytes, empty bytes, JSON | `unsupported schema`, then valid request still works | Pure comparison after dispatch |
| Navigation | Permit only the editor at the root or index page of `tauri://localhost` | Separate predicate test |
| Browser adapter | Match, unsupported version and generic denial produce distinct labels | Chromium with a JavaScript double |

The app manifest in [build.rs](build.rs) enables ACL checks on application
commands. The inline capability in [tauri.conf.json](tauri.conf.json)
grants only `allow-check-schema` to the local webview labelled `editor`.
There is no remote grant or core permission set. Default Cargo features
are disabled. The plugin registers a navigation predicate and no commands.
The global Tauri interface is visible to bundled scripts. Framework
internals such as channel response fetching are outside this matrix.

[Mock IPC](https://docs.rs/tauri/2.13.1/tauri/test/fn.get_ipc_response.html)
passes a supplied label and URL through Tauri's message dispatcher with
the generated context. The URL comes from the test. Local origin checks
do not constrain individual paths. The separate navigation test cannot
establish what a real frame or redirect can do. See the pinned
[dispatcher](https://docs.rs/crate/tauri/2.13.1/source/src/webview/mod.rs)
and [manifest generation](https://docs.rs/tauri-build/2.8.1/tauri_build/struct.AppManifest.html).

The sole valid application command compares 17 bytes and returns a constant. There
are no application mutations on any path. This does not measure framework
side effects. Transport allocation and decoding precede the handler.
Do not extend this fixture to arbitrary payloads or editing authority
without pre-decode bounds, rate controls and a reviewed caller policy.

## Replay on Debian 13 amd64

Use rustup, a native linker, pkg-config, GTK 3, WebKitGTK 4.1 and X11
development packages. The initial host lacked WebKitGTK development files.
This test used a private tree of Debian packages checked against the signed
trixie index, with pkg-config, link and runtime library paths pointing to
that tree. A system with the development packages already installed can
use its normal paths. See [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/).

This directory has its own workspace and toolchain. The book still uses
Rust 1.88.0. The first build with that compiler failed the minimum Rust
version check for Tauri and GTK crates requiring 1.92. Provision tools and
locked dependencies online first, then build offline. Start at repository root.

```bash
cd tests/f07/desktop
rustup toolchain install 1.94.1 --profile minimal --component rustfmt,clippy
cargo +1.94.1 fetch --locked --target x86_64-unknown-linux-gnu
pkg-config --modversion gtk+-3.0 webkit2gtk-4.1
export CARGO_BUILD_JOBS=2 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
cargo +1.94.1 fmt --all -- --check
cargo +1.94.1 check --locked --offline --workspace --all-targets
cargo +1.94.1 clippy --locked --offline --workspace --all-targets -- -D warnings
temp=$(mktemp -d)
export XDG_DATA_HOME="$temp/data" XDG_CONFIG_HOME="$temp/config"
export XDG_CACHE_HOME="$temp/cache" XDG_STATE_HOME="$temp/state"
cargo +1.94.1 test --workspace --offline --locked
cargo +1.94.1 build --offline --locked
```

## Evidence and limits

2026-12-21 UTC, Linux x86-64, Rust and Cargo 1.94.1, rustfmt 1.8.0,
Clippy 0.1.94, pkg-config 1.8.1, GTK 3.24.49 and WebKitGTK 2.52.6.
The [lockfile](Cargo.lock) pins Tauri 2.13.1, tauri-build 2.8.1 and
Wry 0.58.2. SHA-256 of the lockfile is
`fe06a062348d03b21bb9b994f4e97e0f04957bc5d1066f82e3bae03c1ecff4c7`.
Tauri and tauri-build declare Apache-2.0 OR MIT. GTK and WebKit bindings
here declare MIT. Native components have separate notices in the Debian
packages. No third-party sources or built executables are included.
Transitive licensing, provenance and redistribution review remain open.

The first test build needed an explicit runtime parameter on the
navigation plugin builder. After that correction, the mock window tried
to create its data directory under a read-only home. Pointing the XDG
directories at private temporary storage fixed that setup error. At
`b02ab61`, formatting, all-target checks and Clippy passed, and both
navigation and mock IPC tests passed. The generated application manifest
listed only the allow and deny permissions for `check_schema`.

The locked development build linked an x86-64 ELF executable. Local
SHA-256 was `8d140d5e10396e742e7b22a5068456b0f6de5ebe2cff3cf546e5a8edad6ad16c`.
This observation is specific to the local build environment.

No display session, live WebKit launch, native installer, packaged permissions,
release build, assistive technology, audio or device check. Bundling is
disabled. Before granting any real resource access, replay this matrix
against installed artifacts and inspect effective permissions, navigation,
frames, command side effects and transport limits. F07 remains open.

## Installed development check · follow-up to #15

Start in `tests/f07/desktop` after the setup above. Use the same Rust
and Linux pins and environment, Bash 5.2.37 and GNU coreutils 9.7.

```bash
bash -n verify.sh
bash verify.sh
```

[verify.sh](verify.sh) uses [Cargo install](https://doc.rust-lang.org/cargo/commands/cargo-install.html)
with the local source, locked dependencies, offline mode and the debug
profile. It creates a private temporary installation, starts the installed
binary with `--verify-policy` from an empty directory and requires the
success message within 30 seconds. The temporary installation and mock
data are removed on exit. No service, display or device is required.

The policy check reads the five asset names and the inline local
capability from Tauri's generated context. It requires exactly the
`editor` webview grant for `allow-check-schema`, with no window or remote
grant. The mock schema dispatcher uses the desktop registration function.
A second mock app under the same generated policy supplies counting
doubles for recording and an out-of-scope file request. Both requests
must fail at the ACL and leave the count at zero. These handlers are
absent from the desktop dispatcher. The mock labels and URLs are supplied
by the test. The asset assertion checks names, not content authenticity.

On 2026-12-21 UTC at `1f1628ef76e13e10b379cd4260fb978fce275490`,
formatting, all-target checks, Clippy with warnings denied, both Rust
tests and the two Bash commands passed. The installed check reported
`F07 installed policy checks passed (mock IPC, no live WebKit)`.
Local SHA-256 of this development executable was
`8bb24ab83f2cecebcf76e73c09e6a37a28140d7efe75b4ee1c8ce2f86067943f`.
There was no change to the toolchain, lockfile or capability grant.

For the [review regression](../../../docs/audits/followup/editor.md),
in a disposable copy replace only the desktop `.invoke_handler` argument
in `configure` with `|_| false`. Running
`cargo test --locked --offline --workspace -- policy::generated_acl_and_handler`
then exited 101 with `Command check_schema not found`. A live WebKit
request, frame identity, installer and signed package still need
independent tests. The check confers no new authority.
