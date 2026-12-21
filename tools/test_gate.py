import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import gate
import rehearse


class GateTests(unittest.TestCase):
    def test_all_changes_require_both_jobs(self):
        for change in ["docs only", "shared lock", "current tree"]:
            with self.subTest(change=change):
                expected = dict(gate.identity(), inputs=change)
                results = {job: {"result": "success", "outputs": expected}
                           for job in ("rust", "publication")}
                gate.reconcile(expected, results)
                for job, report in results.items():
                    with self.assertRaises(ValueError):
                        gate.reconcile(expected, {job: report})
                    for result in ("cancelled", "skipped", "failure"):
                        with self.assertRaises(ValueError):
                            gate.reconcile(expected, {**results, job: dict(report, result=result)})
                    for key in expected:
                        wrong = {**expected, key: "other"}
                        with self.assertRaises(ValueError):
                            gate.reconcile(expected, {**results, job: dict(report, outputs=wrong)})

    def test_rehearsal(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        pdf = root / "gain.pdf"
        pdf.write_bytes(b"synthetic")
        record = root / "evidence.json"
        record.write_text(json.dumps({"commit": "current", "dirty": False,
                                      "outputs": {pdf.name: rehearse.digest(pdf)}}))
        expected = rehearse.digest(record)
        rehearse.verify(root, "clean-rebuild", "current", expected)
        for origin, revision, checksum in [
            ("pr", "current", expected), ("clean-rebuild", "old", expected),
            ("clean-rebuild", "current", "untrusted"),
        ]:
            with self.assertRaises(ValueError):
                rehearse.verify(root, origin, revision, checksum)
        for extra in ("local-only.so", "local-only.txt"):
            planted = root / extra
            planted.write_text("synthetic restricted input")
            with self.assertRaisesRegex(ValueError, "changed output"):
                rehearse.verify(root, "clean-rebuild", "current", expected)
            planted.unlink()
        pdf.write_bytes(b"substitution")
        with self.assertRaisesRegex(ValueError, "changed output"):
            rehearse.verify(root, "clean-rebuild", "current", expected)
