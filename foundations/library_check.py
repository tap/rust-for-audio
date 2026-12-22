"""I.24–25. Public trace checks and an instructor replay in a disposable tone."""
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parent
FIXED = ("--locked", "--offline")
PEAK = "(Some(0.5), None)"
BOTH = "(Some(0.5), Some(0.25))"
MIN = "(None, None)"
ENERGY = "(None, Some(0.25))"
CASES = [(), ("--no-default-features",), ("--no-default-features", "--features", "stats"),
         ("--features", "stats")]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def cargo(project, *args, expected=0):
    result = subprocess.run(["cargo", "+1.88.0", *args], cwd=project, capture_output=True,
                            text=True)
    check(result.returncode == expected, f"{args}: {result.stdout}{result.stderr}")
    return result.stdout


def response(lines):
    check(len(lines) == 8, "expected eight frames")
    values = []
    for frame, row in enumerate(lines):
        i, delay, pole = row.split()
        # The short stimulus and both ideal responses are exactly binary32.
        pair = float(delay), float(pole)
        target = (0.5 if frame == 3 else 0.0), 0.125 * 0.75 ** frame
        check(int(i) == frame and pair == target, f"unexpected response at {frame}")
        values.append(pair)
    return values


def matrix(project, profile=()):
    flags = []
    for args in CASES:
        lines = cargo(project, "run", *FIXED, "-p", "tone", "--bin", "tone", *profile,
                      *args).splitlines()
        flags.append(lines[0])
        response(lines[1:])
    return flags


def gate(path):
    # Build this one fixed PCM fixture independently of the writer and reader.
    header = struct.pack("<4sI8sIHHIIHH4sI", b"RIFF", 1956, b"WAVEfmt ", 16, 1, 1,
                         48000, 96000, 2, 16, b"data", 1920)
    counts = [0, 2048, 0, -2048] * 240
    counts[-1] = 0
    check(path.read_bytes() == header + struct.pack("<960h", *counts), "review I.07 gate.wav")


def plot(text, path):
    lines = text.splitlines()
    check(lines and lines[0] == PEAK, "select tone defaults")
    values = response(lines[1:])
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 670 350">',
           '<title>Parallel responses to a 0.5 FS impulse at frame zero</title>',
           '<desc>Delay returns the impulse at 3. The pole starts at 0.125 FS and '
           'decays by a factor of 0.75 each frame.</desc>',
           '<rect width="670" height="350" fill="white"/>',
           '<g font-family="sans-serif" fill="#17314a" font-size="15">',
           '<text x="24" y="27">FS</text>',
           '<text x="90" y="27">Delay (squares) and pole (circles)</text>',
           '<text x="315" y="339">Frame</text>']
    for i in range(5):
        y = 277 - 56 * i
        svg.append(f'<path d="M80 {y}H634" stroke="#ccd5dc"/>')
        svg.append(f'<text x="20" y="{y + 5}">{i / 8:g}</text>')
    for i, (delay, pole) in enumerate(values):
        x = 91 + 75 * i
        y = 277 - 448 * delay
        svg.append(f'<path d="M{x} 277V{y}" stroke="#0a7672" stroke-width="2"/>')
        svg.append(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" fill="#0a7672"/>')
        svg.append(f'<circle cx="{x}" cy="{277 - 448 * pole}" r="4" fill="#ad3616"/>')
        svg.append(f'<text x="{x-4}" y="309">{i}</text>')
    with path.open("x", encoding="utf-8") as out:
        out.write("\n".join(svg + ["</g></svg>\n"]))


def replay(project):
    """Run only in verify.py's fresh disposable directory after I.23."""
    packet = ROOT / "library"
    manifest = project / "Cargo.toml"
    starter = (packet / "Cargo.toml").read_text()
    answer = (ROOT / "answers/workspace.toml").read_text()
    manifest.write_text(starter)
    shutil.copytree(packet / "dsp", project / "dsp")
    shutil.copyfile(packet / "main.rs", project / "src/main.rs")
    cargo(project, "generate-lockfile", "--offline")
    lock = (project / "Cargo.lock").read_bytes()
    packages = tomllib.loads(lock.decode())["package"]
    check(packages == [{"name": "tone", "version": "0.1.0", "dependencies": ["tone_dsp"]},
                       {"name": "tone_dsp", "version": "0.1.0"}], "expected local pair")
    for source, result in ((starter, [PEAK, PEAK, BOTH, BOTH]),
                           (starter.replace('default = ["monitor"]', 'default = []'),
                            [PEAK, PEAK, BOTH, BOTH]),
                           (answer, [PEAK, MIN, ENERGY, BOTH])):
        manifest.write_text(source)
        for profile in ([], ["--release"]):
            check(matrix(project, profile) == result, "feature selection")
    print("I.24 both implicit-default variants rejected and four feature selections verified")

    gate(project / "out/gate.wav")
    test = project / "dsp/tests/response.rs"
    test.parent.mkdir()
    starter = (packet / "response.rs").read_text()
    for source in [starter, starter.replace("(actual - target).abs() <= 0.001", "actual == target")]:
        test.write_text(source)
        for profile in ([], ["--release"]):
            failure = cargo(project, "test", *FIXED, "-p", "tone_dsp", "--test", "response",
                            *profile, expected=101)
            check("tolerance_contract ... FAILED" in failure, failure)
    shutil.copyfile(ROOT / "answers/response.rs", test)
    cargo(project, "fmt", "--all", "--", "--check")
    cargo(project, "check", *FIXED, "--workspace", "--all-targets")
    cargo(project, "clippy", *FIXED, "--workspace", "--all-features", "--all-targets",
          "--", "-D", "warnings")
    cargo(project, "doc", *FIXED, "-p", "tone_dsp", "--no-deps")
    for profile in ([], ["--release"]):
        report = cargo(project, "test", *FIXED, "--workspace", *profile)
        for name in ("state_is_local", "tolerance_contract", "impulse", "Delay<N>::tick"):
            check(any(name in line and " ... ok" in line for line in report.splitlines()), report)
    trace = cargo(project, "run", *FIXED, "-p", "tone", "--bin", "tone")
    plot(trace, project / "out/impulse.svg")
    check((project / "Cargo.lock").read_bytes() == lock, "unexpected workspace change")
    print("I.25 two bad comparisons rejected, workspace tests and plot passed")


if __name__ == "__main__":
    if sys.argv[1:] == ["features"]:
        check(matrix(Path.cwd()) == [PEAK, MIN, ENERGY, BOTH], "review the four feature rows")
        print("All four meter selections and impulse responses match.")
    elif sys.argv[1:] == ["bytes"]:
        gate(Path("out/gate.wav"))
        print("Verified the 44-byte PCM header and 1,920 sample bytes.")
    elif sys.argv[1:] == ["plot"]:
        plot(sys.stdin.read(), Path("out/impulse.svg"))
        print("Verified eight frames. Open out/impulse.svg.")
    else:
        raise SystemExit("expected features, bytes or plot")
