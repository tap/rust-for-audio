"""Replay the I.01–04 trial in one fresh Cargo project, or check printed values."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

PACKET = Path(__file__).resolve().parent
CARGO = ["cargo", "+1.88.0"]
FLAGS = ["--locked", "--offline", "--bin", "tone"]
GOALS = {"sample": "0.500000\n", "gain": "dry 0.250000\nprobe -0.031250\nwet 0.062500\n"}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def replay(project):
    def cargo(*args, expected=0):
        result = subprocess.run(CARGO + list(args), cwd=project, text=True, capture_output=True)
        require(result.returncode == expected, f"{args}\n{result.stdout}{result.stderr}")
        return result.stdout

    main = project / "src/main.rs"
    cargo("generate-lockfile", "--offline")
    manifest = tomllib.loads((project / "Cargo.toml").read_text())
    require(manifest["package"]["edition"] == "2024", "edition")
    lock = (project / "Cargo.lock").read_bytes()
    require(tomllib.loads(lock.decode())["package"] == [{"name": "tone", "version": "0.1.0"}],
            "expected tone alone")
    cargo("check", *FLAGS)
    cargo("build", *FLAGS)
    cargo("test", *FLAGS)
    require(cargo("run", *FLAGS) == "Hello, world!\n", "I.02 greeting")
    print("I.01–02 fresh package, lock and greeting passed")

    def listing(path, anchor):
        source = (PACKET / path).read_text()
        begin, end = f"// ANCHOR: {anchor}", f"// ANCHOR_END: {anchor}"
        require(source.startswith(begin + "\n") and source.endswith(end + "\n")
                and source.count(begin) == source.count(end) == 1, path)
        return source

    def observe(source, expected):
        main.write_text(source)
        cargo("fmt", "--all", "--", "--check")
        cargo("check", "--all-targets", "--offline", "--locked")
        cargo("clippy", "--all-targets", "--offline", "--locked", "--", "-D", "warnings")
        cargo("test", *FLAGS)
        for profile in ([], ["--release"]):
            output = cargo("run", *FLAGS, *profile)
            require(output == expected, f"expected {expected!r}, got {output!r}")
        return output

    def task(name, start, initial, wrong, mistaken):
        solution = listing(f"answers/{name}.rs", name)
        goal = GOALS[name]
        require(observe(start, initial) != goal, "starter met goal")
        require(observe(wrong, mistaken) != goal, "wrong edit met goal")
        require(observe(solution, goal) == goal, "solution missed goal")
        print(f"{name} starter, wrong edit and answer distinguished in debug and release")

    sample = listing("sample.rs", "sample")
    task("sample", sample, "0.250000\n", sample.replace("0.25_f32", "0.125_f32"), "0.125000\n")

    broken = listing("immutable.rs", "gain")
    main.write_text(broken)
    diagnostics = cargo("check", *FLAGS, "--message-format=json", expected=101)
    messages = [json.loads(line) for line in diagnostics.splitlines()]
    errors = [r["message"] for r in messages if r["reason"] == "compiler-message"
              and r["message"]["level"] == "error"]
    require(len(errors) == 1 and errors[0]["code"]["code"] == "E0384", diagnostics)
    spans = [(s["file_name"], s["is_primary"], s["line_start"], s["line_end"],
              s["column_start"], s["column_end"]) for s in errors[0]["spans"]]
    require(spans == [("src/main.rs", False, 8, 8, 9, 13),
                      ("src/main.rs", True, 10, 10, 5, 15)], diagnostics)
    fixed = listing("gain.rs", "gain")
    require(fixed == broken.replace("let gain = 1.", "let mut gain = 1."), "repair drift")
    main.write_text(fixed)
    cargo("check", *FLAGS, "--message-format=json")
    print("I.04 E0384 at 10:5, binding at 8:9, minimal repair passed")
    task("gain", fixed, "dry 0.250000\nprobe -0.125000\nwet 0.125000\n",
         fixed.replace("gain = 0.5;", "gain = 0.25;"),
         "dry 0.250000\nprobe -0.062500\nwet 0.062500\n")
    require((project / "Cargo.lock").read_bytes() == lock, "lock changed")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(CARGO + ["new", "--bin", "--edition", "2024", "--vcs", "none",
                                    "--offline", "tone"], cwd=temp, check=True)
            replay(Path(temp) / "tone")
    else:
        require(len(sys.argv) == 2 and sys.argv[1] in GOALS, "use sample or gain")
        require(sys.stdin.read() == GOALS[sys.argv[1]], "Output differs. Revisit your prediction.")
        print("Output matches. Explain the edit before moving on.")
