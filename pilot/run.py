"""Offline M2 harness. Keep exercises in the learner's own working directory."""
import argparse
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
RUST = ["rustc", "+1.88.0", "--edition=2024"]


def command(args, cwd, expect=None):
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True)
    if expect:
        if not result.returncode or expect not in result.stderr:
            raise ValueError(f"expected failure containing {expect}: {result.stderr}")
    elif result.returncode:
        raise ValueError(result.stderr)
    return result


def equal(actual, expected):
    if actual != expected:
        raise ValueError(f"observed {actual!r}, expected {expected!r}")


def wav_check(path, frames, peak):
    with wave.open(str(path), "rb") as f:
        equal((f.getnchannels(), f.getframerate(), f.getsampwidth(), f.getnframes()),
              (1, 48000, 2, frames))
        samples = struct.unpack(f"<{frames}h", f.readframes(frames))
        for frame, sample in enumerate(samples):
            equal(sample, (0, peak, 0, -peak)[frame % 4])
    print(f"{frames} frames, peak {peak/32768} FS")


def trial(name, path, work, failure=None):
    binary = work / name
    if name == "tone":
        command([*RUST, path, "-o", binary], work)
        # Every invocation gets a new empty directory.
        command([binary], work, "create fresh output file")
        (work / "out").mkdir()
        command([binary], work)
        wav_check(work / "out/tone.wav", 960, 2048)
    elif name == "sample":
        command([*RUST, path, "-o", binary], work)
        equal(command([binary], work).stdout, "0.250\n")
    else:
        lib = work / "liblearner.rlib"
        command([*RUST, "--crate-type=lib", "--crate-name=learner", path, "-o", lib], work)
        command([*RUST, ROOT / "checks" / (name + ".rs"), "--extern", f"learner={lib}",
                 "-o", binary], work, failure)
        if not failure:
            command([binary], work)


def diagnostic(name, work, displace=False):
    path = work / f"{name}.rs"
    code, spans, stdout = {
        "moved": ("E0382", [(20, 21, False), (51, 52, False), (91, 96, True)],
                  "[0.5]\n[0.5]\n"),
        "alias": ("E0502", [(58, 60, False), (77, 83, True), (122, 130, False)], "[0.5]\n"),
    }[name]
    source = (ROOT / "guide" / path.name).read_text()
    lines = source.splitlines(keepends=True)
    if displace:
        lines[-2] = "\n" + lines[-2]
    path.write_text("".join(lines))
    args = [*RUST, "--error-format=json", path, "-o", work / name]
    observed = command(args, work, code)
    errors = [json.loads(s) for s in observed.stderr.splitlines()]
    relevant = [e for e in errors if e["level"] == "error" and (e["code"] or e["spans"])]
    equal([e["code"]["code"] for e in relevant], [code])
    equal(sorted((s["byte_start"], s["byte_end"], s["is_primary"])
                 for s in relevant[0]["spans"] if s["file_name"] == str(path)), spans)
    if name == "alias":
        lines.insert(3, lines.pop(-2))
    else:
        lines[2] = lines[2].replace("= a;", "= &a;")
    path.write_text("".join(lines))
    command(args, work)
    equal(command([work / name], work).stdout, stdout)
    path.write_text(source)
    command(args, work, code)  # undo the repair, compilation must fail again


def guides(work):
    for name, expected in [
        ("sample", "0.125\n"),
        ("lend", "[0.0, -0.25]\n"),
        ("buffer", "0.5 0.5 [0.5, -0.25] [0.125]\n[0.125]\n[0.0625]\n"),
        ("iteration", "0.5\n-0.25\n0.25\n-0.125\nframes 2\n"),
    ]:
        command([*RUST, ROOT / "guide" / (name + ".rs"), "-o", name], work)
        equal(command([work / name], work).stdout, expected)
    command(["g++", "-std=c++17", ROOT / "guide/move.cpp", "-o", "move"], work)
    command([work / "move"], work)
    for name in ("moved", "alias"):
        diagnostic(name, work)
        try:
            diagnostic(name, work, displace=True)
        except ValueError as error:
            if "observed" not in str(error):
                raise
        else:
            raise ValueError(f"{name} accepted displaced use")
    command([*RUST, ROOT / "guide/tone.rs", "-o", "tone"], work)
    command([work / "tone"], work, "create fresh output file")
    (work / "out").mkdir()
    command([work / "tone"], work)
    wav_check(work / "out/tone.wav", 480, 4096)
    original = (work / "out/tone.wav").read_bytes()
    command([work / "tone"], work, "create fresh output file")
    equal((work / "out/tone.wav").read_bytes(), original)


def verify():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        guides(work)
        # An inherent method can shadow a bad trait method on dot calls.
        hidden = work / "shadow.rs"
        hidden.write_text((ROOT / "starter/pole.rs").read_text() +
                          "\nimpl Pole { pub fn tick(&mut self, x: f32) -> f32 { "
                          "self.state += 0.25 * (x-self.state); self.state } }\n")
        try:
            trial("pole", hidden, work)
        except ValueError as error:
            if "assertion" not in str(error):
                raise
        else:
            raise ValueError("inherent method masked wrong trait")
    changes = {
        "sample": ("0.25_f32", "0.125_f32", "observed"),
        "tone": ("0.0625_f32", "0.125_f32", "observed"),
        "ownership": ("samples[i] *= factor;", "samples[i] *= factor.abs();", "assertion"),
        "pole": ("input - self.state", "input", "assertion"),
    }
    for name, (old, replacement, reason) in changes.items():
        for variant in ("starter", "wrong", "solutions"):
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)
                path = work / f"{name}.rs"
                base = ROOT / ("starter" if variant == "starter" else "solutions") / path.name
                shutil.copyfile(ROOT / "guide/writer.rs", work / "writer.rs")
                text = base.read_text()
                if variant == "wrong":
                    if old not in text:
                        raise ValueError("wrong edit no longer applies")
                    text = text.replace(old, replacement)
                path.write_text(text)
                if name == "ownership" and variant == "starter":
                    trial(name, path, work, "E0308")
                else:
                    try:
                        trial(name, path, work)
                    except ValueError as error:
                        if variant == "solutions" or reason not in str(error):
                            raise
                    else:
                        if variant != "solutions":
                            raise ValueError(f"{name} accepted {variant}")
                print(name, variant, "passed" if variant == "solutions" else "rejected")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=["sample", "tone", "ownership", "pole", "verify"])
    parser.add_argument("source", nargs="?", type=Path)
    args = parser.parse_args()
    if args.task == "verify":
        verify()
    elif not args.source:
        parser.error("supply your .rs file")
    else:
        with tempfile.TemporaryDirectory() as temp:
            trial(args.task, args.source.resolve(), Path(temp))
        print("Numeric check passed. Record the explanation separately.")
