"""F08 and the collected offline reader. Run every job for every diff, including deletions and renames."""
import json
import os
import subprocess
import sys

REQUIRED = {"rust", "publication", "collection"}
COLLECTION = "I-IV/offline+reader"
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
        wanted = dict(expected, features=COLLECTION) if job == "collection" else expected
        if report["result"] != "success" or report["outputs"] != wanted:
            raise ValueError(f"unsatisfied job {job}")


if __name__ == "__main__":
    candidate = identity()
    if candidate["revision"] != os.environ["GITHUB_SHA"]:
        raise ValueError("wrong checkout")
    if sys.argv[1:] in (["report"], ["report-collection"]):
        if sys.argv[1] == "report-collection":
            candidate["features"] = COLLECTION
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
