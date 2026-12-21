"""Offline consistency checks for one proposed F06 device protocol. Never admits audio."""

import argparse
import json
import re
import sys
from pathlib import Path

CALLS = 20_000
PERIOD_NS = 64 * 1_000_000_000 // 48_000
LIMIT_NS = PERIOD_NS // 2
PROFILE = {
    "protocol": "f06-device-v1",
    "host": "dedicated",
    "graph": "mono-f32-delay-gain-v1",
    "rate_hz": 48_000,
    "frames": 64,
    "event_cap": 8,
    "span_cap": 9,
    "warmup": 0,
    "calls": CALLS,
    "completed_fades": CALLS // 2,
    "limit_ns": LIMIT_NS,
}
PINS = {"target", "device", "backend", "build", "load", "instrumentation"}
COUNTERS = {
    "device_underruns", "device_overruns", "discontinuities", "lost_records",
    "allocations", "frees", "resolutions", "materializations", "initializations",
    "waits",
}
PATHS = ("fade_down", "retirement_full", "fade_up", "reply_full")
WORK = {
    "frames": 64, "inspected": 8, "applied": 8, "late": 0, "stale": 0,
    "future": 0, "pending": 1, "spans": 9, "snapshots": 1, "attempts": 1,
}


def require(condition, context):
    if not condition:
        raise ValueError(context)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def load(path):
    with path.open("rb") as handle:
        data = handle.read(8_000_001)
    require(len(data) <= 8_000_000, "file too large")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object)


def fields(obj, keys, context):
    require(type(obj) is dict and obj.keys() == keys, f"{context} fields")


def fixed(obj, expected, context):
    for key, value in expected.items():
        # Python equality alone would allow False and 0.0 in place of zero.
        require(type(obj[key]) is type(value) and obj[key] == value, f"{context}.{key}")


def digest(value, key):
    require(type(value) is str and re.fullmatch("[0-9a-f]{64}", value), key)


def timings(samples):
    ordered = sorted(samples)
    count = len(ordered)
    return {
        "count": count, "first_ns": samples[0], "median_ns": ordered[count // 2 - 1],
        "p99_ns": ordered[count * 99 // 100 - 1],
        "p999_ns": ordered[count * 999 // 1000 - 1], "max_ns": ordered[-1],
        "excess": sum(ns > LIMIT_NS for ns in samples),
        "overruns": sum(ns > PERIOD_NS for ns in samples),
    }


def validate(plan, report):
    fields(plan, {"profile", "calibration_id", "empty_ns", "run_id"}, "plan")
    fields(report, {"profile", "run_id", "counters", "callbacks"}, "report")
    for key in ("run_id", "calibration_id"):
        digest(plan[key], key)
    require(plan["run_id"] != plan["calibration_id"], "reused calibration ID")
    require(report["run_id"] == plan["run_id"], "run_id")
    profile = plan["profile"]
    fields(profile, PROFILE.keys() | PINS, "plan.profile")
    fixed(profile, PROFILE, "plan.profile")
    for key in PINS:
        digest(profile[key], key)
    fields(report["profile"], profile.keys(), "report.profile")
    fixed(report["profile"], profile, "report.profile")

    empty = plan["empty_ns"]
    require(type(empty) is list and len(empty) == 1000 and
            all(type(ns) is int and 0 < ns <= LIMIT_NS for ns in empty), "calibration")
    fields(report["counters"], COUNTERS, "counters")
    fixed(report["counters"], dict.fromkeys(COUNTERS, 0), "counters")

    rows = report["callbacks"]
    require(type(rows) is list and len(rows) == CALLS, "callback count")
    elapsed, fades = [], []
    keys = WORK.keys() | {"start_frame", "path", "completed", "migration_bytes", "ns"}
    for i, row in enumerate(rows):
        context = f"callback[{i}]"
        fields(row, keys, context)
        fade = i % 2 == 0
        fixed(row, WORK, context)
        fixed(row, {
            "start_frame": i * 64, "path": PATHS[i % 4],
            "completed": int(fade), "migration_bytes": 4 if fade else 0,
        }, context)
        ns = row["ns"]
        require(type(ns) is int and 0 < ns < 2**64, f"{context}.ns")
        elapsed.append(ns)
        if fade:
            fades.append(ns)

    summary = {
        "empty_timer": timings(empty), "callbacks": timings(elapsed),
        "completed_fades": timings(fades), "first_ns_by_path": dict(zip(PATHS, elapsed)),
    }
    require(not summary["callbacks"]["excess"], f"headroom exceeded {summary}")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        result = validate(load(args.plan), load(args.report))
    except (OSError, ValueError, RecursionError) as error:
        print(f"rejected, live=unqualified ({error})", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    print("consistent for review only, live=unqualified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
