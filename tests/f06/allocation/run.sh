#!/usr/bin/env bash
# Offline only. Invoke from the repository root.
set -euo pipefail
export LC_ALL=C
rustc -Vv
clippy-driver -V
rustfmt --version
[[ $(rustc -V) == "rustc 1.88.0 (6b00bc388 2025-06-23)" ]]
[[ $(rustc -vV | awk '/^host:/ {print $2}') == x86_64-unknown-linux-gnu ]]

src=tests/f06/allocation
mkdir -p target/f06
out=$(mktemp -d target/f06/allocation.XXXXXXXX)
echo "Artifacts: $out"
flags=(--edition 2024 -D warnings)
rustfmt --edition 2024 --check --config skip_children=true "$src"/{main,probe}.rs
for variant in baseline planted; do
    dir="$out/$variant"
    mkdir "$dir"
    cp "$src/main.rs" "$dir/"
    if [[ $variant == baseline ]]; then
        cp tests/f06/budget.rs "$dir/"
    else
        # Second reply stall. A balanced pair must still fail.
        sed '/^    let mut report = Service::default();$/a\        if !slots.reply \&\& start == 448 { drop(black_box(Box::new(start))); }' \
            tests/f06/budget.rs > "$dir/budget.rs"
    fi
    cat "$src/probe.rs" >> "$dir/budget.rs"
    clippy-driver "${flags[@]}" --emit=metadata "$dir/main.rs" -o "$dir/main.rmeta"
    for profile in debug opt; do
        options=()
        if [[ $profile == opt ]]; then options=(-O); fi
        rustc "${flags[@]}" "${options[@]}" "$dir/main.rs" -o "$dir/$profile"
        status=0
        log="$dir/$profile.txt"
        "$dir/$profile" > "$log" 2>&1 || status=$?
        echo "$variant $profile status=$status"
        cat "$log"
        if [[ $variant == baseline ]]; then
            [[ $status == 0 ]]
            grep -Fxq 'clean calls=20000 paths=[5000, 5000, 5000, 5000] live=unqualified' "$log"
        else
            [[ $status == 2 ]]
            grep -Fxq 'reject index=7 path=reply_full Counts { alloc: 1, zeroed: 0, realloc: 0, free: 1 }' "$log"
        fi
    done
done
sha256sum tests/f06/budget.rs "$src"/{main.rs,probe.rs,run.sh} \
    "$out"/{baseline,planted}/{budget.rs,main.rs,debug,opt,debug.txt,opt.txt} > "$out/SHA256SUMS"
sha256sum --check "$out/SHA256SUMS"
