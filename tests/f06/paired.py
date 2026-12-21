"""One offline F06 series on Linux. See PAIRED.md before replay."""

import os
from pathlib import Path
import resource
import subprocess
import sys
import time

CGROUP = Path("/sys/fs/cgroup")
ORDER = ("AB", "BA", "AB", "BA")
WORKER = """
import time
deadline = time.monotonic() + 2
print("ready", flush=True)
while time.monotonic() < deadline:
    sum(range(10000))
"""


def snapshot(workers):
    fields = dict(row.split() for row in (CGROUP / "cpu.stat").read_text().splitlines())
    keys = ("usage_usec", "nr_periods", "nr_throttled", "throttled_usec")
    result = {k: int(fields[k]) for k in keys}
    for i, worker in enumerate(workers):
        stat = Path(f"/proc/{worker.pid}/schedstat")
        result[f"worker{i}_ns"] = int(stat.read_text().split()[0])
    return result


def trial(binary, condition, log):
    workers = []
    try:
        if condition == "B":
            for _ in range(2):
                workers.append(subprocess.Popen(
                    [sys.executable, "-I", "-S", "-c", WORKER], stdout=subprocess.PIPE
                ))
            for worker in workers:
                if worker.stdout.readline() != b"ready\n":
                    raise RuntimeError("worker startup")
            time.sleep(0.05)

        before = snapshot(workers)
        # Only the observer is reaped between these reads.
        # Keep its output even on rejection or crash.
        start = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0 = time.monotonic_ns()
        status = subprocess.run([binary], stdout=log, stderr=subprocess.STDOUT).returncode
        elapsed = time.monotonic_ns() - t0
        end = resource.getrusage(resource.RUSAGE_CHILDREN)
        print(f"exit={status} wall_ns={elapsed}",
              f"user_us={round((end.ru_utime - start.ru_utime) * 1e6)}",
              f"system_us={round((end.ru_stime - start.ru_stime) * 1e6)}",
              f"voluntary={end.ru_nvcsw - start.ru_nvcsw}",
              f"involuntary={end.ru_nivcsw - start.ru_nivcsw}", file=log)

        after = snapshot(workers)
        delta = {k: after[k] - v for k, v in before.items()}
        print(" ".join(f"{k}={v}" for k, v in delta.items()), file=log)
        if any(v < 0 for v in delta.values()) or any(
            worker.poll() is not None or delta[f"worker{i}_ns"] == 0
            for i, worker in enumerate(workers)
        ):
            raise RuntimeError("invalid counters or missing worker activity")
        return status
    finally:
        for worker in workers:
            worker.terminate()
            worker.wait()
            worker.stdout.close()


def main(build):
    inputs = ["tests/f06/budget.rs", "tests/f06/checks.rs", "tests/f06/run.sh",
              build / "budget", build / "callback.asm"]
    manifest = subprocess.check_output(["sha256sum", *inputs])
    if manifest != (build / "SHA256SUMS").read_bytes():
        raise SystemExit("need an intact run.sh --check build")
    if Path("/proc/self/cgroup").read_text().strip() != "0::/":
        raise SystemExit("need cgroup v2 at namespace root")
    out = build / "paired"
    out.mkdir()
    print(f"Artifacts: {out}", flush=True)
    with (out / "host.txt").open("x") as log:
        print("revision", subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                  text=True).strip(), file=log)
        print("python", sys.version, file=log)
        print(os.uname().release, os.uname().machine, time.strftime("%FT%TZ", time.gmtime()),
              file=log)
        print("affinity", sorted(os.sched_getaffinity(0)), "scheduler", os.sched_getscheduler(0),
              "cpu.max", (CGROUP / "cpu.max").read_text().strip(), file=log)
        print("pairs", *ORDER, file=log)

    statuses = []
    for i, pair in enumerate(ORDER, 1):
        for condition in pair:
            time.sleep(0.25)
            path = out / f"{i}{condition}.txt"
            with path.open("x") as log:
                try:
                    status = trial(build / "budget", condition, log)
                except (OSError, RuntimeError, KeyError, ValueError, IndexError) as error:
                    print("incomplete", repr(error), file=log)
                    status = 1
            report = path.read_text()
            print(path.name, report, sep="\n", flush=True)
            expected = {0: "Ok(())", 2: "Err(Headroom)"}.get(status)
            marker = f"synthetic_screen={expected} live=unqualified"
            statuses.append(status if marker in report.splitlines() else 1)

    with (out / "SHA256SUMS").open("x") as log:
        script = Path(__file__).relative_to(Path.cwd())
        subprocess.run(["sha256sum", script, build / "SHA256SUMS", *sorted(out.glob("*.txt"))],
                       stdout=log, check=True)
    if any(code not in (0, 2) for code in statuses):
        return 1
    return max(statuses)


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
