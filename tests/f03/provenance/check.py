"""Trusted local GCC build only. Never launch the resulting worker."""

import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

CC1 = "/usr/libexec/gcc/x86_64-linux-gnu/14/cc1plus"
CLANG = "libclang-cpp.so.19.1"
LLVM = "libLLVM.so.19.1"
HOST = Path("/usr/lib/x86_64-linux-gnu")
START = '#include "..." search starts here:\n#include <...> search starts here:\n'
END = "End of search list.\n"
NAMES = "2d8cb35337c4328274e8f3ca274afd764cc9b96b1f26bd2fcfb27d53af89ddbb"
CONTENTS = "cc17ee8b1397b673ee5da193b3375165030123af58a112c5add47be198ecad96"
MACROS = "08b7a1607e151e88021f9758531f86a6441e8e73d1332f60a79b58a3717c88c9"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def pin(path, target, digest):
    require(Path(path).resolve(strict=True) == target, "resolved file")
    with open(path, "rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == digest, "input hash")


def gcc(include, depfile, *args):
    command = ["g++", "-std=c++17", "-march=x86-64", "-O0", "-Wall", "-Wextra", "-Werror",
               "-isystem", str(include), "-MD", "-MT", "worker", "-v", "-MF", depfile, *args]
    return subprocess.run(command, env={"PATH": "/usr/bin:/bin", "TMPDIR": os.getcwd()},
                          stdin=subprocess.DEVNULL, capture_output=True, check=True)


def search(log, include):
    roots, closed, _ = log.partition(START)[2].partition(END)
    require(log.count(START) == log.count(END) == 1 and closed, "search markers")
    expected = [str(include), "/usr/include/c++/14", "/usr/include/x86_64-linux-gnu/c++/14",
                "/usr/include/c++/14/backward", "/usr/lib/gcc/x86_64-linux-gnu/14/include",
                "/usr/local/include", "/usr/include/x86_64-linux-gnu", "/usr/include"]
    require(roots == "".join(f" {p}\n" for p in expected),
            "search roots")


def frontend(log, include, preprocessing):
    commands = [line for line in log.splitlines() if "/cc1plus " in line]
    require(len(commands) == 1, "frontend count")
    prefix = " " + CC1 + (" -E" if preprocessing else "") + " -quiet -v -imultiarch x86_64-linux-gnu"
    prefix += " -MD probe.d -MF " + ("macros.d" if preprocessing else "build.d")
    prefix += f" -MT worker -D_GNU_SOURCE -isystem {include} probe.cpp"
    if preprocessing:
        expected = (prefix + " -march=x86-64 -std=c++17 -Wall -Wextra -Werror -O0"
                    " -fasynchronous-unwind-tables -dM -dumpbase probe.cpp -dumpbase-ext .cpp")
        require(commands[0] == expected, "frontend flags")
    else:
        expected = (prefix + " -quiet -dumpdir probe- -dumpbase probe.cpp -dumpbase-ext .cpp"
                    " -march=x86-64 -O0 -Wall -Wextra -Werror -std=c++17 -version"
                    " -foffload-options=-l_GCC_m -fasynchronous-unwind-tables -o ")
        output = re.escape(os.getcwd()) + r"/cc[a-zA-Z0-9]{6}\.s"
        require(re.fullmatch(re.escape(expected) + output, commands[0]), "frontend flags")


def names(depfile, stage):
    words = Path(depfile).read_text().replace("\\\n", " ").split()
    require(words[:2] == ["worker:", "probe.cpp"], "rule")
    paths = [Path(word) for word in words[2:]]
    require([str(p) for p in paths] == words[2:], "header spelling")
    labels = []
    for path in paths:
        require(path.is_absolute(), "absolute path")
        labels.append("stage/" + str(path.relative_to(stage)) if path.is_relative_to(stage)
                      else str(path))
    encoded = ("\n".join(labels) + "\n").encode()
    require(hashlib.sha256(encoded).hexdigest() == NAMES, "header names")
    return paths


def contents(digests):
    require(hashlib.sha256(b"".join(digests)).hexdigest() == CONTENTS, "header bytes")


def macros(data):
    require(hashlib.sha256(data).hexdigest() == MACROS, "macro table")


def reject(reason, check, *args):
    try:
        check(*args)
    except ValueError as error:
        if str(error) == reason:
            return
        raise
    raise ValueError(f"control passed unexpectedly: {reason}")


def replay(root):
    stage = root.parent.parent
    require(root == stage / "lib/llvm-19" and stage.name == "usr"
            and not stage.is_relative_to("/usr") and re.fullmatch(r"[/A-Za-z0-9_.-]+", str(root)),
            "private staging tree")
    include = root / "include"
    pin("/usr/bin/g++", Path("/usr/bin/x86_64-linux-gnu-g++-14"),
        "6b3696e4dcb85e1c949c732a02befa50e3983ecf94ce7e8e58d9d503b954b79d")
    pin(CC1, Path(CC1), "3064a74d411cc6a72fa3d8d2ce47d72925a42807d89d60618d8467b0eb10c948")
    Path(CLANG).symlink_to(root / "lib" / CLANG)
    Path(LLVM).symlink_to(HOST / LLVM)
    pin(CLANG, stage / "lib/x86_64-linux-gnu" / CLANG,
        "0108c687d2f500d77687984c46c9fad663782603f5c623e3c14224c155b4fd21")
    pin(LLVM, HOST / LLVM, "3523f50f635d2a1ea47518a392451f2854b92823ceaf1345fb806099dd1a3b8a")
    shutil.copyfile(Path(__file__).resolve().parents[1] / "probe.cpp", "probe.cpp")
    pin("probe.cpp", Path.cwd() / "probe.cpp",
        "02477565967d8f7eabd06b6e39a87b5db291a4776b611edba9c1508575ab8e3f")

    pre = gcc(include, "macros.d", "-E", "-dM", "probe.cpp")
    search(pre.stderr.decode(), include)
    frontend(pre.stderr.decode(), include, True)
    macros(pre.stdout)
    headers = names("macros.d", stage)
    digests = []
    for path in headers:
        require(path.resolve(strict=True) == path, "canonical header")
        digests.append(hashlib.sha256(path.read_bytes()).digest())
    contents(digests)

    # Preprocess only. This wrapper preserves the final macro table.
    shadow = Path.cwd() / "shadow"
    wrapper = shadow / "clang/Basic/Version.h"
    wrapper.parent.mkdir(parents=True)
    wrapper.write_text("#include_next <clang/Basic/Version.h>\n")
    altered = gcc(include, "shadow.d", "-E", "-dM", "-I" + str(shadow), "probe.cpp")
    macros(altered.stdout)
    reject("search roots", search, altered.stderr.decode(), include)
    reject("header names", names, "shadow.d", stage)
    reject("header bytes", contents, [bytes(32), *digests[1:]])
    reject("macro table", macros, pre.stdout + b"#define EXTRA 1\n")

    build = gcc(include, "build.d", "probe.cpp", "./" + CLANG, "./" + LLVM, "-o", "probe")
    log = build.stderr.decode()
    search(log, include)
    frontend(log, include, False)
    truncated = END + START + log.partition(START)[2].partition(END)[0]
    reject("search markers", search, truncated, include)
    reject("frontend flags", frontend, log.replace("-march=x86-64 ", "-march=native "), include, False)
    names("build.d", stage)
    pin("probe", Path.cwd() / "probe",
        "57c35b1c3767e50da029f877b4071db93821fadda38787bc1c6fa64efb800e8f")
    print(f"F03 verified {len(headers)} headers, {len(pre.stdout.splitlines())} macro lines,"
          " worker hash and six rejections")


if __name__ == "__main__":
    if len(sys.argv) != 2 or "CI" in os.environ:
        print("Local replay only. Supply the private LLVM 19 root.", file=sys.stderr)
        sys.exit(2)
    os.umask(0o077)
    tree = Path(sys.argv[1]).resolve(strict=True)
    with TemporaryDirectory(dir="/tmp") as work:
        os.chdir(work)
        replay(tree)
