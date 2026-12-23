"""Run in the same pinned environment as tools/edition.py."""
from unittest import TestCase, main
from unittest.mock import patch

from edition import Edition, destination, document, excerpt, inspect_links, offline, run, verify, REPO
from edition import check_layout, verify_diagnostic, verify_inventory


class EditionTests(TestCase):
    def test_pinned_destination(self):
        paths = {"book/volume-3/desk/model.js", "book/volume-3/answers.md"}
        src = "book/volume-3/src/01.md"
        self.assertTrue(destination("../desk/model.js", src, {}, paths, "abc")
                        .endswith("/blob/abc/book/volume-3/desk/model.js"))
        self.assertEqual(destination("../answers.md", src, {"book/volume-3/answers.md": "aIII"},
                                     paths, "abc"), "#aIII")
        for bad in ("../../../../outside", "../../fake.md", "file:///tmp/file", "//host"):
            with self.assertRaises(ValueError):
                destination(bad, src, {}, paths, "abc")

    def test_anchors(self):
        row = dict(anchor="s", begin="2", end="3")
        code = "// ANCHOR: s\n  alpha\n    beta\n// ANCHOR_END: s\n"
        self.assertEqual(excerpt(code, row), "alpha\n  beta")
        for edited in (code * 2, code.replace("END: s", "END: t"), code.replace("  alpha\n", "")):
            with self.assertRaises(ValueError):
                excerpt(edited, row)

    def test_internal_references(self):
        anchor = '<h2 id="x">A</h2>'
        inspect_links(anchor + '<a href="#x">go</a>')
        for bad in (anchor * 2, '<a href="#missing">bad</a>'):
            with self.assertRaises(ValueError):
                inspect_links(bad)

    def test_missing_or_changed_extraction(self):
        checks = [("p", "Predict this"), ("pre", "a  b")]
        with patch("edition.run", return_value="abcdef0\fPredict this\na  b"), \
                patch("edition.code_positions", return_value=iter([("ab", 70, 5)])):
            self.assertEqual(verify("fixture.pdf", checks, "abcdef0"), 2)
        for text in ("old rev\fPredict this\na  b", "abcdef0\fa  b",
                     "abcdef0\fPredict this\na b", "abcdef0\fa  b\nPredict this"):
            with self.subTest(text=text), patch("edition.run", return_value=text):
                with self.assertRaises(ValueError):
                    verify("fixture.pdf", checks, "abcdef0")

    def test_page_end_list_markers(self):
        checks = [("p", "Compile and invoke both entries")]
        page = "abcdef0\fCompile and invoke\n1.\n2.\nRUST FOR AUDIO\fboth entries"
        with patch("edition.run", return_value=page), patch("edition.code_positions", return_value=[]):
            self.assertEqual(verify("test.pdf", checks, "abcdef0"), 3)
        for bad in (page.replace("both ", ""), page.replace("2.", "4.")):
            with patch("edition.run", return_value=bad), self.assertRaises(ValueError):
                verify("test.pdf", checks, "abcdef0")

    def test_preserve_relative_indentation(self):
        code = [("pre", "let a = 0;\n    let b = 1;")]
        rows = [("leta=0;", 70, 5), ("letb=1;", 90, 5)]
        check_layout(code, iter(rows))
        with self.assertRaisesRegex(ValueError, "indentation"):
            check_layout(code, iter([rows[0], ("letb=1;", 70, 5)]))

    def test_inventory_drift(self):
        e = Edition([3, 4], run("git", "rev-parse", "HEAD").strip())
        verify_inventory(e.rows, e.inventory, e.data)
        removed = e.rows.pop("IV.15")
        with self.assertRaisesRegex(ValueError, "listing ID"):
            e.build()
        e.rows["IV.15"] = removed
        for bad in (dict(e.rows["III.03"], begin="8", end="17"), e.rows["III.04"]):
            with self.assertRaisesRegex(ValueError, "III.03"):
                verify_inventory({**e.rows, "III.03": bad}, e.inventory, e.data)
        path = e.inventory["IV.15"]["fixture"]
        for attribute in ("#[ignore]", "#[cfg(any())]"):
            edited = e.data[path].replace("#[test]\nfn iv_15_block", attribute +
                                          "\n#[test]\nfn iv_15_block")
            with self.assertRaisesRegex(ValueError, "Rust test"):
                verify_inventory(e.rows, e.inventory, {**e.data, path: edited})
        del e.data[e.inventory["IV.15"]["fixture"]]
        with self.assertRaisesRegex(ValueError, "test for"):
            verify_inventory(e.rows, e.inventory, e.data)

    def test_wrong_compiler_range(self):
        e = Edition([1], run("git", "rev-parse", "HEAD").strip())
        row = e.rows["I.16"]
        for first, last in [(2, 9), (24, 25)]:
            with self.assertRaisesRegex(ValueError, "outside excerpt"):
                verify_diagnostic(dict(row, begin=first, end=last), e.data[row["file"]], "E0382")

    def test_listing_class(self):
        with self.assertRaises(ValueError):
            document("# Chapter\n\n~~~rust\nfn main() {}\n~~~")

    def test_embedded_source(self):
        body = (f'<body id="start"><a href="{REPO}blob/rev/file.md#L2-L3">code</a>'
                f'<a href="{REPO}blob/rev/file.md#hello-world">heading</a></body>')
        with patch("edition.committed", return_value="# Hello world\n<script>\nend\n"):
            web, paper = offline(body, "rev")
            self.assertIn('href="#src1-L2"', web)
            self.assertIn('href="#src1-L1"', web)
            self.assertIn('&lt;script&gt;', web)
            self.assertNotIn('<script>', web)
            self.assertIn('href="#file1"', paper)
            self.assertNotIn('&lt;script&gt;', paper)
            with self.assertRaises(ValueError):
                offline(body.replace("L2-L3", "L4-L5"), "rev")

    def test_coverage(self):
        edition = Edition([1, 2, 3, 4], run("git", "rev-parse", "HEAD").strip())
        for lesson in edition.rows:
            self.assertTrue(edition.listing(lesson).pre.get_text().strip())
        for path in edition.targets:
            self.assertIn(path, edition.tracked, path)
        ids = [f"{roman}.{num:02}" for roman, count in
               (("I", 26), ("II", 20), ("III", 30), ("IV", 34)) for num in range(1, count + 1)]
        import re
        curriculum = run("git", "show", "HEAD:docs/CURRICULUM.md")
        self.assertEqual(re.findall(r"^\| ([IV]+\.\d\d) \|", curriculum, re.M), ids)


if __name__ == "__main__":
    main()
