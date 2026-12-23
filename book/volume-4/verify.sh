#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -I first.py
python3 -I inspect_kernel.py
(
    cd lab
    cargo +1.88.0 fmt --all -- --check
    cargo +1.88.0 check --workspace --all-targets --frozen
    cargo +1.88.0 clippy --workspace --all-targets --frozen -- -D warnings
    cargo +1.88.0 test --workspace --frozen
    cargo +1.88.0 test --workspace --release --frozen
)
[[ $(bash run.sh '(gain(4)|delay(2))') == '[0.0, 0.0, 0.25, -0.125]' ]]
status=0
bash run.sh 'gain(04)' || status=$?
[[ $status == 2 ]]
bash run.sh lesson 34
