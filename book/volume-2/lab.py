"""Volume II. Run one numbered probe, a repair against its tests, or the suite."""
from pathlib import Path
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "engine"
RUST = ["rustc", "+1.88.0", "--edition=2024"]
CARGO = ["cargo", "+1.88.0"]
REPAIRS = ["01", "02", "05", "10", "11", "20"]


def require(ok, why):
    if not ok:
        raise SystemExit(why)


def run(*cmd, cwd=ROOT, expect=0, env=None, stdout_only=False):
    job = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, env=env)
    if job.returncode != expect:
        raise SystemExit(f"{cmd} status {job.returncode}\n{job.stdout}{job.stderr}")
    return job.stdout if stdout_only else job.stdout + job.stderr


def cargo(action, *args):
    return run(*CARGO, action, "--frozen", *args, cwd=ENGINE)


def repairs(directory, library, src, ids, correct, opt):
    exe = directory / "grade"
    run(*RUST, "--test", "exercises/grade.rs", "--extern", library, *opt, "-o", exe,
        env={**os.environ, "REPAIRS": str(src.resolve())})
    for number in ids:
        name = "task" + number
        report = run(exe, "--exact", name, expect=0 if correct else 101)
        mark = "ok" if correct else "FAILED"
        require(f"test {name} ... {mark}" in report and "running 1 test" in report, report)
    print(src.name, *ids, "accepted" if correct else "rejected as predicted", *opt)


def boundary_controls(directory, library, opt):
    # Make each boundary fail independently, even if the other case is correct.
    solution = Path("exercises/solution.rs").read_text()
    for condition, label in [("== 1", "one"), ("> 1", "many")]:
        source = solution.replace(
            "process(&mut Gain(0.5), input);",
            f"let n = input.len() - usize::from(input.len() {condition});"
            "process(&mut Gain(0.5), &mut input[..n]);",
        ).replace("data[mid..]", f"data[mid + usize::from(mid {condition})..]")
        wrong = directory / f"skipped_{label}.rs"
        wrong.write_text(source)
        repairs(directory, library, wrong, ["01", "05"], False, opt)


def mismatch(directory, library, case, code, line, column, old, new):
    for opt in ([], ["-O"]):
        diagnostic(directory, library, case, code, line, column, old, new, opt)


def diagnostic(directory, library, case, code, line, column, old, new, opt):
    file = directory / (case + ".rs")
    text = Path("checks", file.name).read_text()
    require(text.count(old) == 1, "expected one repair")
    file.write_text(text)
    cmd = [*RUST, *opt, "--extern", library, "--error-format=json", "--emit=metadata",
           "--out-dir", directory, file]
    output = run(*cmd, expect=1)
    errors = [json.loads(row) for row in output.splitlines()]
    primary = [(error["code"]["code"] if error["code"] else None,
                Path(span["file_name"]), span["line_start"], span["column_start"])
               for error in errors if error["level"] == "error"
               for span in error["spans"] if span["is_primary"]]
    require(primary == [(code, file, line, column)], output)
    require(sum(error["level"] == "error" and bool(error["spans"])
                for error in errors) == 1, output)
    file.write_text(text.replace(old, new))
    run(*cmd)
    print(case, code, line, column, "and repair confirmed", *opt)


def assembly(directory):
    out = directory / "relay.s"
    run(*RUST, "--crate-name", "relay", "--crate-type", "rlib", "--emit=asm", "-O",
        "-C", "target-cpu=x86-64", "engine/src/lib.rs", "-o", out)
    body = re.search(r"(?ms)^\S*4trim\w*:\n(.*?)^\s*\.size\s", out.read_text())
    require(body, "inspect trim symbol naming for this compiler")
    print(body[1].strip())


TRIPLE = "x86_64-unknown-linux-gnu"


def tree(engine, *flags):
    # Keep Cargo diagnostics (including package-cache lock waits) out of the graph.
    return run(*CARGO, "tree", "--frozen", "--target", TRIPLE, "-e", "normal,build,features",
               "-f", "{p} {f}", *flags, cwd=engine, stdout_only=True).strip()


def minimal_tree(engine):
    graph = tree(engine, "--no-default-features")
    require(graph == f"relay v0.1.0 ({engine})", f"unexpected minimal graph\n{graph}")
    return graph


def dependency_control(directory):
    # The extra crate need never be referenced by Relay to violate this graph.
    copy = directory / "injected"
    shutil.copytree(ENGINE / "src", copy / "src")
    manifest = (ENGINE / "Cargo.toml").read_text()
    (copy / "Cargo.toml").write_text(manifest + '\n[dependencies]\nextra = { path = "extra" }\n')
    extra = copy / "extra"
    (extra / "src").mkdir(parents=True)
    (extra / "Cargo.toml").write_text('[package]\nname="extra"\nversion="0.1.0"\nedition="2024"\n')
    (extra / "src/lib.rs").write_text('pub fn announce() { println!("host only"); }\n')
    run(*CARGO, "generate-lockfile", "--offline", cwd=copy)
    try:
        minimal_tree(copy)
    except SystemExit as error:
        require(str(error).startswith("unexpected minimal graph") and "extra v0.1.0" in str(error),
                str(error))
        print("unused standard-library dependency rejected by graph check")
    else:
        raise SystemExit("unexpected dependency accepted")


def fixed(directory):
    print("host graph", tree(ENGINE))
    print("minimal graph", minimal_tree(ENGINE))
    build = directory / "minimal"
    cargo("rustc", "--target-dir", build, "--target", TRIPLE, "--no-default-features",
          "--lib", "--release", "--", "-C", "panic=abort", "-C", "embed-bitcode=yes")
    archive = build / TRIPLE / "release/librelay.rlib"
    exe = directory / "fixed"
    cmd = [*RUST, "--target", TRIPLE, "-O", "-C", "panic=abort", "-C", "lto",
           "-C", "link-arg=-nostdlib", "-C", "link-arg=-static", "-C", "link-arg=-no-pie",
           "--extern", f"relay={archive}", "checks/fixed.rs", "-o", exe]
    run(*cmd)

    def inspect(*args):
        result = run(*args, exe).strip()
        print(" ".join(args), result or "(empty)", sep="\n")
        return result

    symbols = inspect("nm")
    unresolved = inspect("nm", "-u")
    dynamic = inspect("readelf", "-d")
    require(re.search(r" T _start$", symbols, re.MULTILINE) and not unresolved and
            not re.search("malloc|alloc::|__rust_alloc|calloc|realloc", symbols) and
            "NEEDED" not in dynamic, "unexpected host link evidence")
    print("fixed host image, link only, no unresolved symbols")
    denied = run(*cmd, "--cfg", "planted", expect=1)
    require("E0152" in denied and "panic_impl" in denied, denied)
    print("second panic handler rejected")


def foreign(directory):
    cpp = ["g++", "-std=c++17", "-O2", "-march=x86-64", "-fno-fast-math",
           "-ffp-contract=off", "-Wall", "-Wextra", "-Werror", "-Ichecks"]
    library = directory / "libhalf.a"
    obj = directory / "half.o"
    direct = directory / "direct"
    rust = directory / "client"

    def archive(path):
        run(*cpp, "-c", path, "-o", obj)
        run("ar", "rcs", library, obj)

    cmd = [*RUST, "checks/half.rs", "-L", f"native={directory}", "-l", "static=half",
           "-l", "dylib=stdc++", "-o", rust]
    error = run(*cmd, expect=1)
    require("linking with" in error and "-lhalf" in error, error)
    archive("checks/half.cpp")
    run(*cpp, "checks/direct.cpp", library, "-o", direct)
    run(direct)
    run(*cmd)
    run(rust)
    altered = directory / "changed.cpp"
    altered.write_text(Path("checks/half.cpp").read_text().replace("* 0.5f", "* 0.25f"))
    archive(altered)
    run(*cmd)
    failure = run(rust, expect=101)
    require("check native gain" in failure and "[-0.0625, 0.125]" in failure, failure)
    print("missing archive, two callers and quarter-gain mutation confirmed")


def bounce(directory, target):
    program = target / "release/relay"
    require(run(program, "--witness").strip() == "[0.0, 0.0, 0.25, -0.125]", "witness")
    inp, out = directory / "in.wav", directory / "out.wav"
    def wav(samples):
        pcm = struct.pack(f"<{len(samples)}h", *samples)
        return struct.pack("<4sI8sIHHIIHH4sI", b"RIFF", len(pcm)+36, b"WAVEfmt ",
                           16, 1, 1, 48000, 96000, 2, 16, b"data", len(pcm)) + pcm
    x = [16384, -8192, 1, -1] + [0]*950394 + [3, -3]
    y = [0, 0, 8192, -4096, 1, -1] + [0]*950394 + [2, -2]
    good = wav(x)
    for bad in (good[:-1], good+b"x", b"X"+good[1:]):
        inp.write_bytes(bad)
        run(program, inp, out, expect=1)
        require(not out.exists(), "bad input created file")
    inp.write_bytes(good)
    run(program, inp, out)
    expected = wav(y)
    require(out.read_bytes() == expected, "PCM or header mismatch")
    run(program, inp, out, expect=1)
    require(out.read_bytes() == expected, "overwrite")
    print("two-frame drain, signed ties, file shape and no-clobber passed")


def main(directory):
    args = sys.argv[1:]
    all_labs = args == ["all"]
    number = args[0] if args else ""
    require(all_labs or (len(args) in [1,2] and number in [f"{n:02}" for n in range(1,21)]),
            "use python3 lab.py NN [practice.rs] or python3 lab.py all")
    target = Path(os.environ.get("CARGO_TARGET_DIR", ENGINE / "target")).resolve()
    os.environ["CARGO_TARGET_DIR"] = str(target)
    library = f"relay={target}/debug/librelay.rlib"
    require(f"host: {TRIPLE}" in run("rustc","+1.88.0","-vV"),"use x86-64 Linux GNU")
    if all_labs or len(args)==2 or number in ("07","08","09"):
        cargo("build", "--lib")
    if len(args)==2:
        require(number in REPAIRS, "no editable task for that lesson")
        errors = []
        for opt in ([], ["-O"]):
            try:
                repairs(directory, library, Path(args[1]), [number], True, opt)
            except SystemExit as error:
                errors.append(f"{opt or 'debug'}: {error}")
        require(not errors, "\n".join(errors))
        return
    if all_labs:
        run(*CARGO,"fmt","--all","--","--check",cwd=ENGINE)
        run("rustfmt","+1.88.0","--edition","2024","--check",
            *sorted(Path("checks").glob("*.rs")), *sorted(Path("exercises").glob("*.rs")))
        cargo("check","--all-targets")
        cargo("clippy","--all-targets","--","-D","warnings")
        cargo("test","--doc")
        for flags in ([],["--release"]):
            report = cargo("test", "--test", "listen", *flags)
            require("20 passed" in report,report)
            print("20 engine probes passed",*flags)
            boundary_controls(directory, library, ["-O"] if flags else [])
            for src in ["starter.rs","wrong.rs","solution.rs"]:
                repairs(directory,library,Path("exercises",src),REPAIRS,src=="solution.rs",
                        ["-O"] if flags else [])
        cargo("build","--release")
        bounce(directory,target)
    else:
        opt = ["--release"] if number=="12" else []
        report = cargo("test","--test","listen",*opt,"lab"+number+"_", "--","--nocapture")
        require("1 passed" in report and "running 1 test" in report,report)
        print(report.strip())
    if all_labs or number=="07":
        mismatch(directory, library,"ports","E0271",4,34,"&mut Duplicate, 0.5","&mut relay::Left, 0.5")
    if all_labs or number=="08":
        mismatch(directory, library, "workspace", "E0277", 9, 25,
                 "work.render(stage,", "work.render(&mut gain,")
    if all_labs or number=="09":
        mismatch(directory, library, "foreign", "E0277", 5, 20,
                 "Guard<'static>", "std::cell::Cell<u32>")
        mismatch(directory, library, "sharing", "E0277", 4, 20,
                 "std::cell::Cell<u32>", "u32")
    if all_labs or number=="12":
        assembly(directory)
    if all_labs or number=="13":
        fixed(directory)
        dependency_control(directory)
    if all_labs or number=="14":
        foreign(directory)


if __name__=="__main__":
    require(Path.cwd()==ROOT, "start in book/volume-2")
    with TemporaryDirectory() as scratch:
        main(Path(scratch))
