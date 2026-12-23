"""A listening test spanning four volumes. No device, network or external crate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "book"
DATA = ROOT / "foundations"
FIRST = "(gain(4)|delay(2))"
TRACE = [0, 0, 0.25, -0.125]
FRAMES = 950400


def run(*args, cwd=ROOT, data=b"", expect=0, reason=None):
    p = subprocess.run(args, cwd=cwd, input=data, capture_output=True, timeout=150)
    if p.returncode != expect or (reason is not None and
                                  (p.stdout or p.stderr != (reason + "\n").encode())):
        raise RuntimeError(f"unexpected status {p.returncode} for {args}\n{p.stderr.decode()}")
    return p.stdout


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cargo(manifest, *args):
    return ["cargo", "+1.88.0", "run", "--release", "--quiet", "--frozen",
            "--manifest-path", manifest, "--", *args]


def score(directory):
    # Exercise the actual Volume I worked repair in a fresh package.
    (directory / "src").mkdir()
    (directory / "out").mkdir()
    shutil.copytree(DATA / "library/dsp", directory / "dsp")
    shutil.copyfile(DATA / "answers/workspace.toml", directory / "Cargo.toml")
    shutil.copyfile(DATA / "answers/harbor.rs", directory / "src/main.rs")
    for name in ("output.rs", "score.rs"):
        shutil.copyfile(DATA / "harbor" / name, directory / "src" / name)
    run("cargo", "+1.88.0", "generate-lockfile", "--offline", cwd=directory)
    run(*cargo("Cargo.toml"), cwd=directory)
    source = directory / "out/harbor.wav"
    run("python3", "-I", DATA / "harbor_check.py", source)
    return source


def as_pcm(samples):
    # 16-bit signed PCM, nearest count, ties away from zero.
    output = bytearray()
    for (level,) in struct.iter_unpack("<f", samples):
        require(-0.5 <= level <= 0.5, "unexpected level")
        count = int(abs(level) * 32768 + 0.5)
        output.extend(struct.pack("<h", -count if level < 0 else count))
    return output


def exercise(directory, expression):
    source = score(directory)
    pcm = source.read_bytes()[44:]
    relay = LAB / "volume-2/engine/Cargo.toml"
    editor = ["node", LAB / "volume-3/lab.cjs"]
    compiler = LAB / "volume-4/lab/Cargo.toml"
    outputs = [run(*cargo(relay, "--witness")), run(*editor, FIRST), run(*cargo(compiler, FIRST))]
    require(all(json.loads(data) == TRACE for data in outputs), "unexpected four-frame result")
    print("II, III and IV agree on", TRACE, flush=True)
    # A misspelled stage must never produce usable PCM.
    invalid = [
        ("gain(04)", "invalid integer at offset 5", "byte 6: )"),
        ("gain(-0)", "invalid integer at offset 5", "byte 6: negative zero"),
        ("delay(0)", "delay requires an integer from 1 to 8", "byte 0: parameter range"),
        ("gain(9)", "gain requires an integer from -8 to 8", "byte 0: parameter range"),
        ("gain(4)|delay(2)", "trailing input at offset 7", "byte 7: trailing input"),
    ]
    for bad, js_reason, rust_reason in invalid:
        run(*editor, bad, expect=1, reason=js_reason)
        run(*cargo(compiler, bad), expect=2, reason=rust_reason)
    take = LAB / "tour/Cargo.toml"
    for cmd in ([*editor, expression], cargo(compiler, expression)):
        run(*cmd)
    print("III and IV rejected all five invalid scores", flush=True)
    for path in dict.fromkeys((FIRST, expression)):
        js = run("node", LAB / "tour/take.cjs", path, data=pcm)
        vm = run(*cargo(take, path), data=pcm)
        require(js == vm and len(js) % 4 == 0 and
                FRAMES <= len(vm) // 4 <= FRAMES + 128, "sample stream mismatch")
        print(f"{path} · {len(vm) // 4} equal binary32 frames · {hashlib.sha256(vm).hexdigest()}")
        result = as_pcm(vm)
        if path == FIRST:
            bounce = directory / "out/relay.wav"
            run(*cargo(relay, source, bounce))
            with wave.open(str(bounce)) as reader:
                require(reader.getparams()[:4] == (1, 2, 48000, FRAMES + 2), "engine header")
                require(reader.readframes(FRAMES + 2) == result, "engine PCM differs")
            # Independent integer prediction. No float conversion or plan code.
            expected = bytearray(4)
            for (value,) in struct.iter_unpack("<h", pcm):
                half = (abs(value) + 1) // 2
                expected.extend(struct.pack("<h", -half if value < 0 else half))
            require(result == expected, "two-frame delay or half gain is wrong")
            print("II typed and runtime chains match the delayed PCM prediction")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expression", nargs="?", default=FIRST)
    parser.add_argument("--save", type=Path, help="fresh WAV path for the requested expression")
    args = parser.parse_args()
    if not args.expression.isascii() or not 1 <= len(args.expression) <= 1024:
        parser.error("expected a bounded ASCII score")
    with TemporaryDirectory() as temp:
        os.environ["CARGO_TARGET_DIR"] = str(Path(temp) / "target")
        pcm = exercise(Path(temp), args.expression)
    if args.save:
        with args.save.open("xb") as raw, wave.open(raw, "wb") as out:
            out.setparams((1, 2, 48000, 0, "NONE", "not compressed"))
            out.writeframes(pcm)
        print("Wrote", args.save)


if __name__ == "__main__":
    main()
