import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import gate
import rehearse


class GateTests(unittest.TestCase):
    def test_all_changes_require_all_three_jobs(self):
        for change in ["docs/CURRICULUM.md", "shared lock", "current tree"]:
            with self.subTest(change=change):
                expected = dict(gate.identity(), inputs=change)
                results = {job: {"result": "success", "outputs": expected}
                           for job in ("rust", "publication")}
                with self.assertRaises(ValueError):
                    gate.reconcile(expected, results)
                results["collection"] = {"result": "success", "outputs":
                                         dict(expected, features=gate.COLLECTION)}
                gate.reconcile(expected, results)
                for job, report in results.items():
                    with self.assertRaises(ValueError):
                        gate.reconcile(expected, {k: v for k, v in results.items() if k != job})
                    for result in ("cancelled", "skipped", "failure"):
                        with self.assertRaises(ValueError):
                            gate.reconcile(expected, {**results, job: dict(report, result=result)})
                    for key in expected:
                        wrong = {**report["outputs"], key: "other"}
                        with self.assertRaises(ValueError):
                            gate.reconcile(expected, {**results, job: dict(report, outputs=wrong)})

    def test_collection_is_required_even_for_curriculum_only_changes(self):
        root = Path(__file__).resolve().parents[1] / ".github/workflows"
        workflow = (root / "f08.yml").read_text()
        self.assertIn("on: pull_request\n", workflow)
        self.assertIn("uses: ./.github/workflows/reader.yml", workflow)
        self.assertIn("needs: [rust, publication, collection]", workflow)
        reader = (root / "reader.yml").read_text()
        self.assertIn("python tools/edition_tests.py", reader)
        self.assertIn("python3 tools/gate.py report-collection", reader)
        self.assertNotIn("upload-artifact", reader)
        self.assertNotIn("secrets: inherit", workflow)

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
