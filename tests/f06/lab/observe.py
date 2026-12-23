"""Collect a private pacing trace. This is never a V12 qualification report."""
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import uuid

LAB = Path(__file__).resolve().parent
BUDGET = "39e47e3295bdd78a33de42627b5edca6c38de95f32599be83258112750885c4f"
RATE = 48_000
PERIOD_NUMERATOR = 64 * 1_000_000_000
PERIOD = PERIOD_NUMERATOR // RATE
LIMIT = PERIOD // 2
CALLS = 20_000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def duration(text):
    require(re.fullmatch(r"[1-9][0-9]{0,19}", text), "expected positive decimal")
    value = int(text)
    require(value < 2**64, "invalid timing")
    return value


def summarize(stream, mode):
    rows = csv.reader(stream, strict=True)
    require(next(rows, []) == ["mode", "start_frame", "elapsed_ns", "applied",
                               "pending", "completed", "entry_interval_ns"], "header")
    times, intervals = [], []
    for i, row in enumerate(rows):
        require(i < CALLS and len(row) == 7 and row[0] == mode and row[1] == str(i * 64)
                and row[3:6] == ["8", "1", str(1 - i % 2)], f"shape at {i}")
        if i == 0:
            require(row[6] == "0", "first interval")
        else:
            interval = duration(row[6])
            require(interval >= times[-1], f"overlapping work at {i}")
            intervals.append(interval)
        times.append(duration(row[2]))
    require(len(times) == CALLS, "coverage")
    return {
        "status": "unqualified", "mode": mode, "calls": len(times),
        "first_ns": times[0], "max_ns": max(times), "fade_max_ns": max(times[::2]),
        "p999_ns": sorted(times)[19_979], "above_limit": sum(t > LIMIT for t in times),
        "above_period": sum(t > PERIOD for t in times),
        "entry_intervals": {
            "count": len(intervals), "span_ns": sum(intervals),
            "min_ns": min(intervals), "max_ns": max(intervals),
            # Use the unrounded period for these descriptive counts.
            "below_half_period": sum(t * RATE * 2 < PERIOD_NUMERATOR for t in intervals),
            "above_two_periods": sum(t * RATE > PERIOD_NUMERATOR * 2 for t in intervals),
        },
        "underruns": "unknown", "allocations": "unknown", "frees": "unknown",
    }


def observe(mode, exe, folder):
    # Never replace an earlier attempt. Partial files remain on any failure.
    folder.mkdir(mode=0o700)
    manifest = {
        "mode": mode, "run_id": folder.name, "host": platform.system(),
        "revision": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                            cwd=LAB, text=True).strip(),
        "requested": "mono f32 48000 Hz 64 frames", "binary_sha256": digest(exe),
        "budget_sha256": digest(LAB.parent / "budget.rs"),
        "lock_sha256": digest(LAB / "Cargo.lock"),
    }
    if mode == "capture":
        manifest["device"] = os.environ["F06_DEVICE"]
    with (folder / "calibration.txt").open("xb") as output:
        subprocess.run([exe, "calibrate"], stdout=output, timeout=10, check=True)
    calibration = folder / "calibration.txt"
    samples = calibration.read_text().splitlines()
    require(len(samples) == 1000 and all(duration(x) <= LIMIT for x in samples), "clock")
    manifest["calibration_sha256"] = digest(calibration)
    (folder / "attempt.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    with (folder / "raw.csv").open("xb") as output:
        subprocess.run([exe, mode], stdout=output, timeout=90, check=True)
    raw = folder / "raw.csv"
    with raw.open(newline="", encoding="ascii") as stream:
        summary = summarize(stream, mode)
    summary["raw_sha256"] = digest(raw)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Pacing data collected. Hardware qualification remains closed.", flush=True)
    if summary["above_limit"]:
        print("Timing screen rejected.", flush=True)
        if mode == "capture":
            return 2
    return 0


def main(mode):
    require(mode in ("capture", "rehearse"), "mode")
    require(digest(LAB.parent / "budget.rs") == BUDGET, "unexpected workload source")
    if mode == "capture":
        require(os.environ.get("F06_ARM") == "isolated-silent-output"
                and os.environ.get("F06_DEVICE", "").strip(), "lab disarmed")
        root = Path(os.environ["F06_EVIDENCE_ROOT"])
        require(root.is_absolute() and root.is_dir()
                and not root.resolve().is_relative_to(LAB.parents[2]), "private storage")
    flags = ["--features", "device"] if mode == "capture" else []
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        subprocess.run(["cargo", "+1.88.0", "build", "--locked", "--offline", "--release",
                        "--target-dir", target, *flags], cwd=LAB, check=True)
        exe = target / "release" / ("f06-lab.exe" if os.name == "nt" else "f06-lab")
        if mode == "rehearse":
            root = target
        return observe(mode, exe, root / uuid.uuid4().hex)


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "expected one mode")
        sys.exit(main(sys.argv[1]))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, csv.Error):
        sys.exit("Capture incomplete or disabled. Inspect private evidence. Live unqualified.")
