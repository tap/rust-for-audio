"""Check selected patterns of this pinned Rust fixture only. Never loads the output."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


def require(ok, what):
    if not ok:
        raise ValueError(what)


def function_body(ir, name):
    _, found, tail = ir.partition(f"; fixed::{name}\n")
    require(found, f"missing {name} body (possibly an alias)")
    return tail.split("\n}", 1)[0]


# ANCHOR: inspection
def check(ir, asm):
    require('target triple = "x86_64-unknown-linux-gnu"' in ir, "target")
    require('target datalayout = "e-' in ir, "byte order")
    witness = function_body(ir, "witness")
    require("fmul float" in witness and "fadd float" in witness, "operations")
    block = function_body(ir, "block")
    require("fmul <4 x float>" in block and "fmul float" in block, "lanes")
    require(re.search(r"^_ZN5fixed7witness[^\n]*:\n[^:]*mulss[^:]*addss", asm, re.M),
            "scalar sequence")
    body = re.search(r"^_ZN5fixed5block\w+:\n(.*?)^\.Lfunc_end", asm, re.M | re.S)
    require(body is not None, "block symbol")
    for instruction in ("mulps", "mulss"):
        require(re.search(rf"^\s*{instruction}\s", body.group(1), re.M), instruction)


with TemporaryDirectory() as target:
    subprocess.run(["rustc", "+1.88.0", "--edition", "2024", "--crate-name", "fixed",
                    "--crate-type=lib", "-C", "opt-level=3", "-C", "target-cpu=x86-64",
                    "--emit=llvm-ir,asm", "--out-dir", target,
                    "lab/kernel/src/lib.rs"], check=True)
    ir = (Path(target) / "fixed.ll").read_text()
    asm = (Path(target) / "fixed.s").read_text()
    try:
        check(ir, asm)
    except ValueError as error:
        raise SystemExit(f"inspection failed: {error}") from None
    try:
        check(ir.replace("; fixed::witness\n", ""), asm)
    except ValueError as error:
        require(str(error).startswith("missing witness body"), "wrong rejection")
    else:
        raise ValueError("missed absent witness body")
    for line in ir.splitlines():
        if line.startswith("target ") or "fmul " in line or "fadd " in line:
            print(line.strip())
    for line in asm.splitlines():
        if line.strip().startswith(("mulss", "mulps", "addss")):
            print(line.strip())
    try:
        check(ir.replace("fmul float", "fmul fast float"), asm)
    except ValueError as error:
        require(str(error) == "operations", "wrong rejection")
    else:
        raise ValueError("missed changed flags")
    for instruction in ("mulps", "mulss"):
        left, block = asm.split("\n_ZN5fixed5block", 1)
        changed = left + "\n_ZN5fixed5block" + block.replace(instruction, "addps")
        changed += f"\nunrelated:\n {instruction} %xmm1, %xmm2\n"
        try:
            check(ir, changed)
        except ValueError as error:
            require(str(error) == instruction, "wrong rejection")
        else:
            raise ValueError(f"misattributed {instruction}")
# ANCHOR_END: inspection
