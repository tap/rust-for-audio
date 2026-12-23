"""Run with the reader environment at the checkout root."""
import unittest
from unittest.mock import patch

from pdf_assets import subsets
from reader import destination, plan, render_module, standalone, verify


class ReaderTests(unittest.TestCase):
    def test_pdf_inventory(self):
        report = "header\nline\nABCDEF+DejaVu-Sans CID TrueType Identity-H yes yes yes 1 0"
        self.assertEqual(subsets(report), {"DejaVu-Sans"})
        for changed in ("", report.replace("Sans", "Unknown"), report.replace("yes", "no", 1)):
            with self.assertRaises(ValueError):
                subsets(changed)

    def test_index(self):
        first = "1. [I.01–02 · A](foundations/README.md)"
        second = "2. [I.03–04 · B](foundations/MORE.md)"
        index = first + "\n" + second
        files = {"README.md", "MORE.md"}
        self.assertEqual(len(plan(index, files)), 2)
        for bad in (first, second, index.replace("03", "04"), index.replace("03", "02")):
            with self.assertRaises(ValueError):
                plan(bad, files)

    def test_single_lesson(self):
        index = "1. [I.01–02 · A](foundations/README.md)\n2. [I.03 · B](foundations/LAST.md)"
        files = {"README.md", "LAST.md"}
        self.assertEqual(plan(index, files)[-1], ("03", "03", "LAST.md"))
        for number in ("02", "04", "03–", "3"):
            with self.assertRaises(ValueError):
                plan(index.replace("03", number), files)

    def test_standalone(self):
        markup = '<head></head><body><a href="#lesson01">Go</a><pre>a  b</pre></body>'
        page = standalone(markup, "body{margin:auto}")
        self.assertIn('<style>body{margin:auto}</style>', page)
        self.assertIn('name="viewport"', page)
        self.assertEqual(markup.split("</head>")[1], page.split("</head>")[1])

    def test_module(self):
        text = "# Topic\n\n## I.01 · Why?\n\n- First\n- Second\n\n~~~bash\necho ' && python3 '\n~~~"
        doc, _ = render_module(text, "01", "01", {}, "abc")
        self.assertEqual(doc.pre.get_text(), "echo ' && python3 '")
        with self.assertRaises(ValueError):
            render_module(text, "01", "02", {}, "abc")

    def test_paths(self):
        self.assertEqual(destination("README.md", {"README.md": "unit01"}, "abc"), "#unit01")
        for bad in ("file:///tmp/a", "//other", "../../../unknown", "missing-file.md"):
            with self.assertRaises(ValueError):
                destination(bad, {}, "HEAD")

    def test_committed_target(self):
        # Local redirects must have no influence on a historical revision.
        with patch("pathlib.Path.resolve", side_effect=AssertionError("local lookup")):
            url = destination("../docs/PILOT_SETUP.md", {}, "HEAD")
            self.assertTrue(url.endswith("/HEAD/docs/PILOT_SETUP.md"))
            with self.assertRaises(ValueError):
                destination("local-only.rs", {}, "HEAD")

    def test_extraction(self):
        pages = ["Revision abcdef0", "First\nSecond\ncargo run\nheader\nfooter"]
        checks = [("li", "First"), ("li", "Second"), ("pre", "cargo run")]
        verify(pages, checks, "abcdef0")
        with self.assertRaises(ValueError):
            verify(pages, checks, "aaaaaaa")
        for changed in ("First\ncargo run", "Second\nFirst\ncargo run",
                        "First\nSecond\ncargorun", "First\nSecond\ncargo  run"):
            with self.assertRaises(ValueError):
                verify([pages[0], changed + "\nheader\nfooter"], checks, "abcdef0")


if __name__ == "__main__":
    unittest.main()
