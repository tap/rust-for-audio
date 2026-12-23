"""I.26. Check a learner render or replay the capstone in a disposable tone workspace."""
import hashlib
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DIGEST = "b9ec824f36e8650f206f9998f4abd80027e381e0dfc2c16ebb6eabf362c9f220"
FRAMES = 950400
BAR = 115200
ECHO = 21600


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def decode(data):
    # Independent canonical RIFF layout, including the length fields.
    header = struct.pack("<4sI8sIHHIIHH4sI", b"RIFF", 36 + FRAMES * 2, b"WAVEfmt ",
                         16, 1, 1, 48000, 96000, 2, 16, b"data", FRAMES * 2)
    require(len(data) == len(header) + FRAMES * 2 and data.startswith(header),
            "expected the complete mono 48 kHz PCM16 file")
    return struct.unpack_from(f"<{FRAMES}h", data, 44)


def verify(data):
    samples = decode(data)
    require(max(map(abs, samples)) <= 16384, "headroom")
    for bar in range(8):
        span = samples[bar * BAR:(bar + 1) * BAR]
        require(max(map(abs, span)) > 2048, f"missing bar {bar + 1}")
    require(any(samples[8 * BAR:8 * BAR + ECHO]), "missing echo tail")
    require(not any(samples[-4800:]), "last 100 ms should be silent")
    require(max(map(abs, samples)) == 11136 and samples[187835] == -11136,
            "check level and delay time")
    require(hashlib.sha256(data).hexdigest() == DIGEST, "unexpected score or sample bytes")
    return samples


def compare(original, variation):
    first = verify(original)
    second = decode(variation)
    start = 7 * BAR + 10 * 7200
    require(first[:start] == second[:start], "an earlier event changed")
    require(first[start:] != second[start:], "same ending")
    require(hashlib.sha256(variation).hexdigest() ==
            "f15430bcf5d0b7bafe14889f86c4513198144103851912129be47585ccb767ed",
            "check the last note and its release")


def replay(project):
    path = project / "out/harbor.wav"
    source = project / "src/main.rs"
    lock = (project / "Cargo.lock").read_bytes()
    require(not path.exists(), "expected a fresh render path")

    def cargo(cmd, *args, status=0):
        command = ["cargo", "+1.88.0", cmd, "--locked", "--offline", *args]
        run = subprocess.run(command, cwd=project, text=True, capture_output=True)
        require(run.returncode == status, f"{command}\n{run.stdout}{run.stderr}")
        return run.stdout + run.stderr

    def listing(file, anchor):
        text = (HERE / file).read_text()
        require(text.splitlines()[0] == f"// ANCHOR: {anchor}"
                and text.splitlines()[-1] == f"// ANCHOR_END: {anchor}", file)
        return text

    for name in ("score", "output"):
        (project / f"src/{name}.rs").write_text(listing(f"harbor/{name}.rs", name))
    starter = listing("harbor/main.rs", "harbor")
    answer = listing("answers/harbor.rs", "harbor")
    wrong = answer.replace("0.375 * echo", "0.5 * echo")
    require(starter.replace("0.0 * echo", "0.375 * echo") == answer, "unrelated answer edit")
    dry = None
    for mode, program in (("starter", starter), ("wrong", wrong), ("answer", answer)):
        source.write_text(program)
        subprocess.run(["cargo", "+1.88.0", "fmt", "--all", "--", "--check"],
                       cwd=project, check=True)
        cargo("check", "--workspace", "--all-targets")
        cargo("clippy", "--workspace", "--all-features", "--all-targets", "--", "-D", "warnings")
        for profile in ([], ["--release"]):
            if mode != "answer":
                failures = cargo("test", "--bin", "tone", *profile, status=101)
                for test in ("echo_arrives_once", "carry_state_over_bar_lines"):
                    require(f"test tests::{test} ... FAILED" in failures, "unexpected failing test")
                require("6 passed; 2 failed" in failures, "unrelated failure")
            else:
                require("8 passed; 0 failed" in cargo("test", "--workspace", *profile),
                        "missing synth tests")
            cargo("run", "--bin", "tone", *profile)
            data = path.read_bytes()
            if mode == "answer":
                samples = verify(data)
                # The two independently rounded PCM sources contribute at most
                # 0.5 + 3/8 * 0.5 counts of uncertainty before final rounding.
                deltas = (abs(y - x - 0.375 * past) for y, x, past in
                          zip(samples[ECHO:], dry[ECHO:], dry))
                require(samples[:ECHO] == dry[:ECHO] and max(deltas) <= 1.19,
                        "expected one delayed copy of the filtered signal")
                denied = cargo("run", "--bin", "tone", *profile, status=1)
                require("AlreadyExists" in denied and path.read_bytes() == data, "output replaced")
            else:
                samples = decode(data)
                if mode == "starter":
                    if dry is None:
                        dry = samples
                    require(samples == dry, "dry profiles disagree")
                try:
                    verify(data)
                except ValueError as error:
                    expected = "missing echo tail" if mode == "starter" else "check level and delay time"
                    require(str(error) == expected, f"unexpected failure for {mode}: {error}")
                else:
                    raise ValueError(f"{mode} passed")
            path.unlink()  # Only in the disposable project, after verifying our own new file.
        print(f"I.26 {mode} distinguished in debug and release")
    original = data
    path.write_bytes(original)
    variation = project / "out/variation.wav"
    require(not variation.exists(), "unexpected variation")
    source.write_text(answer.replace("out/harbor.wav", "out/variation.wav"))
    score = project / "src/score.rs"
    music = score.read_text()
    for note, reason in [(74, "same ending"), (71, "check the last note and its release"),
                         (69, None)]:
        score.write_text(music.replace("69, 76, 73, 69, 74", f"69, 76, 73, 69, {note}"))
        for profile in ([], ["--release"]):
            cargo("run", "--bin", "tone", *profile)
            require(path.read_bytes() == original, "original changed")
            try:
                compare(original, variation.read_bytes())
            except ValueError as error:
                require(reason is not None and str(error) == reason, str(error))
            else:
                require(reason is None, "wrong variation accepted")
            variation.unlink()
    score.write_text(music)
    source.write_text(answer)
    require((project / "Cargo.lock").read_bytes() == lock, "capstone changed the lock")
    print("I.26 original and two altered endings checked in both profiles")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Pass harbor.wav followed optionally by variation.wav")
    try:
        original = Path(sys.argv[1]).read_bytes()
        if len(sys.argv) == 3:
            compare(original, Path(sys.argv[2]).read_bytes())
            print("Variation verified. The earlier events match.")
        else:
            verify(original)
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from error
    if len(sys.argv) == 2:
        print("Glass Harbor verified. 950400 frames, peak 11136 counts, full WAV digest matched.")
