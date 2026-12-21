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
        self.site = proof.SITE.resolve()
        self.previous_pdf = proof.PDF.resolve()
        scratch = self.enterContext(tempfile.TemporaryDirectory())
        for name in ("rust-toolchain.toml", "Cargo.toml", "Cargo.lock",
                     GAIN.parent.parent / "Cargo.toml", *proof.BOOK_INPUTS, Path("tools/html-assets.txt")):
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

    def test_release_test_absent_or_ignored(self):
        for condition in ("#[cfg(debug_assertions)]", "#[cfg_attr(not(debug_assertions), ignore)]"):
            with self.subTest(condition=condition):
                original = self.change(GAIN, "#[test]", condition + "\n    #[test]")
                with self.assertRaisesRegex(ValueError, "skipped in release"):
                    proof.check_gain()
                GAIN.write_text(original)

    def test_wrong_release_binary_only(self):
        self.change(GAIN, "attenuate(&mut block);",
                    "attenuate(&mut block); if !cfg!(debug_assertions) { attenuate(&mut block); }")
        with self.assertRaisesRegex(ValueError, "wrong gain in release"):
            proof.check_gain()

    def test_error_in_setup_at_same_coordinates(self):
        original = MOVED.read_text().splitlines()
        MOVED.write_text("\n".join(["// setup", "fn setup() {", *original[2:-1],
                                    original[0], "fn main() { setup(); }", original[-1], ""]))
        with self.assertRaisesRegex(ValueError, "hidden setup"):
            proof.check_diagnostic(MOVED)

    def test_partial_move(self):
        self.change(MOVED, "vec![0.5_f32, -0.5]", "(vec![0.5_f32, -0.5], 7)")
        self.change(MOVED, "let next", "let (next, _)")
        with self.assertRaisesRegex(ValueError, "wrong cause"):
            proof.check_diagnostic(MOVED)

    def test_allocating_repair(self):
        for rhs in ("samples.clone()", "&samples; let samples = samples.clone()"):
            with self.subTest(rhs=rhs):
                original = self.change(BORROWED, "&samples", rhs)
                with self.assertRaisesRegex(ValueError, "shared borrow"):
                    proof.check_repair()
                BORROWED.write_text(original)

    def test_shell_source_drift(self):
        for key, block in proof.COMMANDS.items():
            original = self.change(CHAPTER, block, block + " --wrong")
            with self.assertRaisesRegex(ValueError, key + ": printed command"):
                proof.check_sources()
            CHAPTER.write_text(original)

    def article(self):
        return proof.BeautifulSoup((self.site / "gain.html").read_text(), "html.parser").main

    def bad_pdf(self, article, message):
        proof.HTML(string=str(article), base_url=str(self.site) + "/").write_pdf(
            proof.PDF, stylesheets=[str(self.site / "proof.css")])
        with self.assertRaisesRegex(ValueError, message):
            proof.check_pdf(proof.PDF, proof.check_sources())

    def test_wrong_command_in_exports(self):
        article = self.article()
        article.select_one("code.language-sh").string = "cargo run -p missing"
        with self.assertRaisesRegex(ValueError, "G1: HTML command"):
            proof.check_html(article, proof.check_sources())
        self.bad_pdf(article, "G1: stale")

    def test_swapped_repeated_and_extended_pdf(self):
        for mode in ("swap", "repeat", "append"):
            article = self.article()
            gain, failing, repair = article.select("code.language-rust")
            if mode == "swap":
                failing.string, repair.string = repair.get_text(), failing.get_text()
                self.bad_pdf(article, "G2: stale")
            elif mode == "repeat":
                repair.string = failing.get_text()
                self.bad_pdf(article, "G3: stale")
            else:
                gain.string = gain.get_text() + "\npub fn previous() {}\n"
                self.bad_pdf(article, "G1: stale")

    def test_missing_print_figure_or_caption(self):
        article = self.article()
        article.img["style"] = "display:none"
        self.bad_pdf(article, "missing PDF plot")
        article = self.article()
        article.img.find_next("p").decompose()
        self.bad_pdf(article, "missing PDF peak caption")

    def test_hidden_or_scaled_plot_keeps_embedded_dimensions(self):
        for style in ("opacity:0", "transform:scale(0.25)", "transform:scaleY(-1)"):
            with self.subTest(style=style):
                article = self.article()
                article.img["style"] = style
                self.bad_pdf(article, "G1: input and half-gain traces")

    def test_wrong_output_curve_with_correct_caption(self):
        # Preserve both trace colors and all original page text.
        proof.SITE.mkdir()
        frames = [0, .5, 1, .5, 0, -.5, -1, -.5, 0]
        for gain in (.25, .375, .4, .6, .625):
            with self.subTest(gain=gain):
                proof.plot(frames, [x * gain for x in frames])
                article = self.article()
                article.img["src"] = (proof.SITE / "gain.png").resolve().as_uri()
                self.bad_pdf(article, "G1: input and half-gain traces")

    def test_before_build_and_before_recording(self):
        for suffix in ("so", "txt"):
            marker = proof.BOOK / f"src/__pycache__/local-only.{suffix}"
            marker.parent.mkdir(exist_ok=True)
            marker.write_text("synthetic local input")
        proof.build_book()
        shutil.copyfile(self.site / "gain.png", proof.SITE / "gain.png")
        proof.verify_assets()
        for suffix in ("so", "txt"):
            planted = proof.SITE / f"local-only.{suffix}"
            planted.write_text("unexpected output")
            with self.assertRaisesRegex(ValueError, "unexpected or missing assets"):
                proof.verify_assets()
            planted.unlink()

    def test_second_borrow_edit(self):
        for path, rhs in [(MOVED, "samples"), (BORROWED, "&samples")]:
            self.change(path, "\n}", f"\n    let samples = 1; let _other = {rhs};\n}}")
        with self.assertRaisesRegex(ValueError, "reviewed vector"):
            proof.check_diagnostic(MOVED)
        with self.assertRaisesRegex(ValueError, "shared borrow"):
            proof.check_repair()

    def test_namesake_in_integration_target(self):
        other = GAIN.parents[1] / "tests/other.rs"
        other.parent.mkdir()
        other.write_text("mod tests { #[test] fn " + proof.LISTINGS[0][4] + "() {} }\n")
        self.change(GAIN, "#[cfg(test)]", "#[cfg(all(test, debug_assertions))]")
        with self.assertRaisesRegex(ValueError, "skipped in release"):
            proof.check_gain()

    def test_box_instead_of_vector(self):
        for path in (MOVED, BORROWED):
            self.change(path, "= vec![0.5_f32, -0.5]", "=Box::new([0.5,-0.5])")
        with self.assertRaisesRegex(ValueError, "reviewed vector"):
            proof.check_diagnostic(MOVED)
