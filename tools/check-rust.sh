#!/usr/bin/env bash
set -euo pipefail
export CARGO_NET_OFFLINE=true
cargo fmt --all -- --check
rustfmt --edition 2024 --check exercises/ownership/moved.rs solutions/ownership/borrowed.rs
cargo check --workspace --all-targets --locked
cargo clippy --workspace --all-targets --locked -- -D warnings
cargo test --workspace --locked
cargo test --workspace --locked --release
test_name=tests::preserves_sign_and_halves_peak
for profile in dev release; do
    cargo test --locked --offline -p gain --bin gain --profile "$profile" -- --exact "$test_name" |
        grep -Fx "test $test_name ... ok"
done
cargo run --locked --offline -p gain
cargo test --locked --offline -p gain
