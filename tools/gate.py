"""F08 only. Run every job for every diff, including deletions and renames."""
import json
import os
import subprocess
import sys

REQUIRED = {"rust", "publication"}
HOST = "x86_64-unknown-linux-gnu"


def git_version(ref):
    return subprocess.check_output(["git", "rev-parse", ref], text=True).strip()


def identity():
    return {"revision": git_version("HEAD"), "inputs": git_version("HEAD^{tree}"),
            "target": HOST, "features": "gain/default"}


def reconcile(expected, jobs):
    if set(jobs) != REQUIRED:
        raise ValueError("missing or unknown job")
    for job, report in jobs.items():
        if report["result"] != "success" or report["outputs"] != expected:
            raise ValueError(f"unsatisfied F08 job {job}")


if __name__ == "__main__":
    candidate = identity()
    if candidate["revision"] != os.environ["GITHUB_SHA"]:
        raise ValueError("wrong checkout")
    if sys.argv[1:] == ["report"]:
        version = subprocess.check_output(["rustc", "-vV"], text=True).splitlines()
        if ("host: " + HOST not in version or "release: 1.88.0" not in version
                or os.environ.get("CARGO_BUILD_TARGET", HOST) != HOST):
            raise ValueError("unexpected compiler or target")
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            for name, value in candidate.items():
                print(f"{name}={value}", file=stream)
    elif sys.argv[1:] == ["verify"]:
        reconcile(candidate, json.loads(os.environ["JOBS"]))
    else:
        raise SystemExit("expected report or verify")
