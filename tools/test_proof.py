"""Run after proof.py. Change only disposable copies of the learner files."""
from contextlib import chdir
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import proof

GAIN, MOVED, BORROWED = [Path(row[2]) for row in proof.LISTINGS]
CHAPTER = proof.BOOK / "src/gain.md"


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.previous_pdf = proof.PDF.resolve()
        scratch = self.enterContext(tempfile.TemporaryDirectory())
        for name in ("rust-toolchain.toml", "Cargo.toml", "Cargo.lock",
                     GAIN.parent.parent / "Cargo.toml", GAIN, MOVED, BORROWED, CHAPTER):
            dest = Path(scratch) / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(name, dest)
        self.enterContext(chdir(scratch))
        proof.OUTPUT.mkdir(parents=True)

    def change(self, path, old, new):
        original = path.read_text()
        self.assertIn(old, original)
        path.write_text(original.replace(old, new))
        return original

    def test_wrong_gain_then_restore(self):
        proof.check_gain()
        solution = self.change(GAIN, "*= 0.5", "*= 0.25")
        Path("solutions/correct.rs").write_text(solution)
        with self.assertRaises(subprocess.CalledProcessError) as failed:
            proof.check_gain()
        self.assertIn("tests::" + proof.LISTINGS[0][4] + " ... FAILED", failed.exception.output)
        GAIN.write_text(solution)
        proof.check_gain()

    def test_missing_test(self):
        self.change(GAIN, proof.LISTINGS[0][4], "different_test")
        with self.assertRaisesRegex(ValueError, "G1: missing target test"):
            proof.check_gain()

    def test_swap_valid_anchors(self):
        self.change(CHAPTER, str(MOVED) + ":moved", str(BORROWED) + ":borrowed")
        with self.assertRaisesRegex(ValueError, "G2: wrong include"):
            proof.check_sources()

    def test_previous_pdf(self):
        self.change(GAIN, "attenuate", "reduce_level")
        proof.check_gain()
        with self.assertRaisesRegex(ValueError, "G1: stale"):
            proof.check_pdf(self.previous_pdf, proof.check_sources())

    def test_same_error_other_line(self):
        self.change(MOVED, '    println!("{samples', '\n    println!("{samples')
        with self.assertRaisesRegex(ValueError, "G2: wrong cause"):
            proof.check_diagnostic(MOVED)

    def test_unexpected_success(self):
        self.change(MOVED, "= samples;", "= &samples;")
        with self.assertRaisesRegex(ValueError, "G2: expected one error"):
            proof.check_diagnostic(MOVED)

    def test_unrelated_error_too(self):
        with MOVED.open("a") as file:
            file.write('fn extra() { let x: i32 = false; }\n')
        with self.assertRaisesRegex(ValueError, "G2: expected one error"):
            proof.check_diagnostic(MOVED)
        self.assertIn("E0382", (proof.OUTPUT / "diagnostic.jsonl").read_text())

    def test_broken_repair(self):
        self.change(BORROWED, "= &samples;", "= samples;")
        with self.assertRaises(subprocess.CalledProcessError):
            proof.check_repair()
