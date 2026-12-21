#!/usr/bin/env bash
# Run inside a new CPython 3.12 environment, with the system libraries installed.
set -euo pipefail
: "${VIRTUAL_ENV:?activate the virtual environment first}"
archive=$(mktemp)
trap 'rm -f -- "$archive"' EXIT
curl --fail --location --silent --show-error --retry 3 \
    https://github.com/rust-lang/mdBook/releases/download/v0.4.52/mdbook-v0.4.52-x86_64-unknown-linux-gnu.tar.gz \
    --output "$archive"
echo "c0b903f01dd8f4edc644372ad2b80b1fdddd12552d37b6a098657cbd8eddd768  $archive" | sha256sum --check
tar -xzf "$archive" -C "$VIRTUAL_ENV/bin" mdbook
python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r tools/requirements.txt
