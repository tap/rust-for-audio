"""Local observation of the worker's host link. Never launch the worker."""

import hashlib
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

TRACE = "ebfdd854814b00c97823951f0a7f1dd07c732915a32607b030a7e1d3d30cc6e0"
TARGETS = "3b6fc7b20757ff163e66b8bed0414731540f02c8df3e89bee484a0022c4e0c1b"
CONTENTS = "bf8fd0d54008333f1f2dd2fb78507ce2404beda8ca49d25d385aaa8639cd0479"
COMMAND = "b4c103b36dec3126ca25d609b94f41e48a76053e25abbebf1d0acddb80cae607"
WORKER = "57c35b1c3767e50da029f877b4071db93821fadda38787bc1c6fa64efb800e8f"
GCC = Path("/usr/libexec/gcc/x86_64-linux-gnu/14")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def match(data, expected, reason):
    require(hashlib.sha256(data).hexdigest() == expected, reason)


def tools(pin):
    pin("/usr/bin/as", Path("/usr/bin/x86_64-linux-gnu-as"),
        "07dd8551ea0aa065975e4dddb8e1bb7dc308d12d54eca22c3858db79467c7cb9")
    pin("/usr/bin/ld", Path("/usr/bin/x86_64-linux-gnu-ld.bfd"),
        "d2766988b6a1b1d1518cdc09242e726d1f24e151e16410ada3092b11ffd9081b")
    for name, digest in [
        ("collect2", "ea31a4cebd9df1b6428c463428d461ccecfe66c897936409d5b2cde0b3af9e27"),
        ("liblto_plugin.so", "1160335db754d964f3560d403aa58e21380b2284439fe75317ffe5652e8bd839"),
        ("lto-wrapper", "290775a27c6dac1f5cc9bb9e7f0265fd955e0c4f7b29aaa04811393144b6f528"),
    ]:
        pin(GCC / name, GCC / name, digest)


def command(log):
    lines = [line for line in log.splitlines(keepends=True) if b"/collect2 " in line]
    require(len(lines) == 1, "command count")
    pattern = rb"(?<=-fresolution=)" + re.escape(os.getcwdb()) + rb"/cc[A-Za-z0-9]{6}\.res(?= )"
    normalized, count = re.subn(pattern, b"RESOLUTION", lines[0])
    require(count == 1, "resolution file")
    match(normalized, COMMAND, "link command")


def label(path, stage):
    for prefix, name in [(stage, "stage/"), (Path.cwd(), "work/")]:
        if path.is_relative_to(prefix):
            return name + str(path.relative_to(prefix))
    return str(path)


def inventory(trace, stage):
    # Never use names from a rejected trace for filesystem reads.
    match(trace, TRACE, "input names")
    paths = [Path(name).resolve(strict=True) for name in trace.decode().splitlines()]
    targets = "".join(label(path, stage) + "\n" for path in paths).encode()
    match(targets, TARGETS, "resolved inputs")
    digests = {}
    for path in set(paths):
        with path.open("rb") as stream:
            digests[path] = hashlib.file_digest(stream, "sha256").hexdigest()
    contents = "".join(digests[path] + "\n" for path in paths).encode()
    match(contents, CONTENTS, "input bytes")


def link(build, snapshot, *options):
    args = ["g++", "-march=x86-64", "-v", *options, "-Wl,-t", "probe.o",
            "./" + build["CLANG"], "./" + build["LLVM"], "-o", "probe2"]
    result = subprocess.run(args, check=True, capture_output=True, stdin=subprocess.DEVNULL,
                            env={"PATH": "/usr/bin:/bin", "TMPDIR": os.getcwd()})
    build["pin"]("probe2", Path.cwd() / "probe2", WORKER)
    Path("probe2").rename(snapshot)
    return result.stdout, result.stderr


def replay(root, build):
    tools(build["pin"])
    build["replay"](root)
    stage = root.parent.parent
    include = root / "include"
    obj = build["gcc"](include, "object.d", "-c", "probe.cpp", "-o", "probe.o")
    build["search"](obj.stderr.decode(), include)
    build["names"]("object.d", stage)
    build["pin"]("probe.o", Path.cwd() / "probe.o",
                 "63bc68e987dea30a2d20cc147487528ccce68f1dd8c1a755c38f3c8fb06a4787")

    trace, log = link(build, "normal")
    command(log)
    inventory(trace, stage)
    reject = build["reject"]
    reject("input names", inventory, trace.rsplit(b"\n", 2)[0] + b"\n", stage)
    reject("input names", inventory, trace + trace.splitlines(keepends=True)[0], stage)
    reject("command count", command, log + log)

    prefix = Path("startup")
    prefix.mkdir()
    empty_trace, empty_log = link(build, "empty", "-Bstartup/")
    require(empty_trace == trace, "unexpected file change")
    require(empty_log.count(b" -Lstartup ") == 1, "unused search root")
    reject("link command", command, empty_log)
    command(empty_log.replace(b" -Lstartup ", b" "))

    original = Path("/usr/lib/gcc/x86_64-linux-gnu/14/crtbeginS.o")
    alias = prefix / original.name
    alias.symlink_to(original)
    alias_trace, alias_log = link(build, "alias", "-Bstartup/")
    before, after = bytes(original) + b"\n", bytes(alias) + b"\n"
    require(trace.count(before) == 1 and alias_trace == trace.replace(before, after)
            and alias.samefile(original), "startup alias")
    reject("input names", inventory, alias_trace, stage)
    reject("link command", command, alias_log)

    # After the last link, substitute a symlink, then change one object byte.
    # Both controls use the original trace. Never link these substitutions.
    private = Path("probe.o")
    saved = private.rename("original.o")
    private.symlink_to(saved)
    reject("resolved inputs", inventory, trace, stage)
    saved.replace(private)
    with private.open("r+b") as stream:
        first = stream.read(1)
        stream.seek(0)
        stream.write(bytes([first[0] ^ 1]))
    reject("input bytes", inventory, trace, stage)
    print("F03 host link: 27 rows, 19 files, three identical workers,"
          " empty prefix and startup alias rejected, five evidence controls passed")


if __name__ == "__main__":
    if len(sys.argv) != 2 or "CI" in os.environ:
        sys.exit(2)
    os.umask(0o077)
    source = Path(__file__).resolve().with_name("check.py")
    match(source.read_bytes(), "55161b0664a38473b9994e9b2c0631818682df1aaa0a16a9b2b8c3ed0d054bb2",
          "build checker")
    baseline = runpy.run_path(str(source))
    tree = Path(sys.argv[1]).resolve(strict=True)
    with TemporaryDirectory(dir="/tmp") as work:
        os.chdir(work)
        replay(tree, baseline)
