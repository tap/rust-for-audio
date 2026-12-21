"""Generated boundary cases only. No device or measured data."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import validate

# Independent expectations for the device protocol. A checker edit must never
# silently change the evidence in these test cases.
EXPECTED_PROFILE = {
    "protocol": "f06-device-v1", "host": "dedicated", "graph": "mono-f32-delay-gain-v1",
    "rate_hz": 48_000, "frames": 64, "event_cap": 8, "span_cap": 9, "warmup": 0,
    "calls": 20_000, "completed_fades": 10_000, "limit_ns": 666_666,
}
EXPECTED_PINS = {"target", "device", "backend", "build", "load", "instrumentation"}
EXPECTED_COUNTERS = {
    "allocations", "frees", "resolutions", "initializations", "materializations",
    "device_underruns", "device_overruns", "discontinuities", "lost_records", "waits",
}


def fixture():
    pins = {key: str(i) * 64 for i, key in enumerate(sorted(EXPECTED_PINS), 1)}
    plan = {
        "profile": EXPECTED_PROFILE | pins, "calibration_id": "a" * 64,
        "empty_ns": [1] * 1000, "run_id": "b" * 64,
    }
    paths = ("fade_down", "retirement_full", "fade_up", "reply_full")
    callbacks = [
        {
            "start_frame": i * 64, "frames": 64, "inspected": 8, "applied": 8,
            "late": 0, "stale": 0, "future": 0, "pending": 1, "spans": 9,
            "snapshots": 1, "attempts": 1, "path": paths[i % 4],
            "completed": 1 - i % 2, "migration_bytes": 4 if i % 2 == 0 else 0,
            "ns": i + 1,
        }
        for i in range(20_000)
    ]
    return plan, {
        "profile": plan["profile"].copy(), "run_id": plan["run_id"],
        "counters": dict.fromkeys(EXPECTED_COUNTERS, 0), "callbacks": callbacks,
    }


class Evidence(unittest.TestCase):
    def setUp(self):
        self.plan, self.report = fixture()
        self.rows = self.report["callbacks"]

    def reject(self, obj, key, values, reason):
        original = obj[key]
        for value in values:
            with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, reason):
                obj[key] = value
                validate.validate(self.plan, self.report)
        obj[key] = original

    def test_exact_limit_and_nearest_rank(self):
        self.rows[-1]["ns"] = 666_666
        summary = validate.validate(self.plan, self.report)
        self.assertEqual(summary["callbacks"], {
            "count": 20_000, "first_ns": 1, "median_ns": 10_000,
            "p99_ns": 19_800, "p999_ns": 19_980, "max_ns": 666_666,
            "excess": 0, "overruns": 0,
        })
        self.assertEqual(summary["completed_fades"]["count"], 10_000)
        self.assertEqual(summary["completed_fades"]["max_ns"], 19_999)

    def test_missing_profile_fields(self):
        for key in sorted(EXPECTED_PROFILE.keys() | EXPECTED_PINS):
            # Even matching omissions in plan and report must fail.
            value = self.plan["profile"].pop(key)
            del self.report["profile"][key]
            with self.subTest(key=key, missing="both"), self.assertRaisesRegex(
                    ValueError, "plan.profile fields"):
                validate.validate(self.plan, self.report)
            self.plan["profile"][key] = value
            with self.subTest(key=key, missing="report"), self.assertRaisesRegex(
                    ValueError, "report.profile fields"):
                validate.validate(self.plan, self.report)
            self.report["profile"][key] = value

    def test_identity(self):
        self.reject(self.plan, "calibration_id", [self.report["run_id"]], "reused")
        self.reject(self.report, "run_id", ["c" * 64], "run_id")
        for key in EXPECTED_PINS:
            self.reject(self.report["profile"], key, ["d" * 64], key)
            self.reject(self.plan["profile"], key, ["unknown"], key)
        for key, value in (("host", "shared"), ("frames", 128), ("event_cap", 9),
                           ("rate_hz", 44100), ("warmup", False), ("limit_ns", 666_667)):
            self.reject(self.report["profile"], key, [value], key)
            self.reject(self.plan["profile"], key, [value], key)

    def test_unknown_or_nonzero_counters(self):
        counters = self.report["counters"]
        for key in sorted(EXPECTED_COUNTERS):
            self.reject(counters, key, [None, "unknown", 1, -1, False, 0.0], key)
            del counters[key]
            with self.assertRaisesRegex(ValueError, "counters fields"):
                validate.validate(self.plan, self.report)
            counters[key] = 0

    def test_coverage(self):
        self.reject(self.plan["empty_ns"], 0, [0, None], "calibration")
        for key, value in (("frames", 32), ("applied", 7), ("inspected", 9),
                           ("spans", 10), ("pending", 0), ("late", 1),
                           ("migration_bytes", 0), ("snapshots", 0), ("attempts", 2)):
            self.reject(self.rows[0], key, [value], key)
        self.reject(self.rows[1], "path", ["fade_up"], "path")
        self.reject(self.rows[2], "start_frame", [0], "start_frame")
        for row in self.rows:
            row["completed"] = 0
        with self.assertRaisesRegex(ValueError, "completed"):
            validate.validate(self.plan, self.report)
        self.rows.pop()
        with self.assertRaisesRegex(ValueError, "callback count"):
            validate.validate(self.plan, self.report)

    def test_first_and_last(self):
        self.reject(self.rows[0], "ns", [0, True, 1.0, -1, None], "ns")
        self.reject(self.rows[0], "ns", [666_667], "headroom")
        self.reject(self.rows[-1], "ns", [2_825_173], "'overruns': 1")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "plan.json"
            report = Path(directory) / "report.json"
            plan.write_text(json.dumps(self.plan))
            for data, code in ((json.dumps(self.report), 0), ('{"x":1,"x":2}', 2),
                               ('{', 2), ('{}', 2)):
                report.write_text(data)
                run = subprocess.run([sys.executable, validate.__file__, plan, report],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertIn("live=unqualified", run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
