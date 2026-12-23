#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/lab"
if [[ $# == 2 && $1 == lesson && $2 =~ ^(0[1-9]|[12][0-9]|3[0-4])$ ]]; then
    log=$(cargo +1.88.0 test --release --lib --frozen "iv_${2}_" -- --nocapture)
    printf '%s\n' "$log"
    grep -q '^test result: ok. 1 passed; 0 failed;' <<< "$log"
    exit
fi
exec cargo +1.88.0 run --quiet --frozen -- "$@"
