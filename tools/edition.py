"""Assemble the four teaching volumes and answer book from one clean revision."""
import argparse
import csv
import hashlib
import html
import io
import math
import json
from itertools import groupby
from collections import deque
import xml.etree.ElementTree as ET
import tarfile
from pathlib import Path
import posixpath
import re
import subprocess
from tempfile import TemporaryDirectory
import textwrap
import unicodedata
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from weasyprint import HTML

from pdf_assets import verify_fonts, with_notice
from reader import check, committed, plan, REPO, run, standalone

VOLUMES = {
    1: ("I", "Rust & Sound", 26, "Render a score and account for every sample."),
    2: ("II", "Composable Audio Systems", 20, "Join stages without losing their histories."),
    3: ("III", "Visual Audio Programming", 30, "Edit a program while keeping its structure intact."),
    4: ("IV", "The Audio Compiler", 34, "Translate a signal path and test its execution."),
}
NAME = "Rust for the Audio DSP Engineer"
OUT = Path("target/edition")
ESC = html.escape


def document(source):
    converted = subprocess.check_output(
        ["pandoc", "-f", "gfm-raw_html", "-t", "html5", "--no-highlight", "--wrap=none"],
        input=source, text=True)
    doc = BeautifulSoup(converted, "html.parser")
    check(len(doc.find_all("h1")) == 1 and not doc.find("img"), "expected one text chapter")
    for heading in doc.select("[id]"):
        del heading["id"]  # Pandoc slugs can collide across chapters.
    for block in doc.select("pre"):
        check(set(block.get("class", [])).intersection({"bash", "sh", "text"}),
              f"expected a shell or text block: {block.get_text()[:60]}")
        if "text" not in block.get("class", []):
            # Keep the Volume I printed pipeline on two shell-valid lines.
            block.code.string = block.get_text().replace(' && python3 "$PACKET/', ' &&\npython3 "$PACKET/')
            subprocess.run(["bash", "-n"], text=True, input=block.get_text(), check=True)
    return doc


def destination(url, path, targets, tracked, revision):
    parts = urlsplit(url)
    if parts.scheme == "https" and parts.hostname:
        return url
    check(not parts.scheme and not parts.netloc and not parts.query and
          re.fullmatch(r"[A-Za-z0-9_./-]*", parts.path) and not parts.path.startswith("/"),
          f"unsupported URL {url} in {path}")
    name = posixpath.normpath(posixpath.join(posixpath.dirname(path), parts.path)) if parts.path else path
    if name in targets and not parts.fragment:
        return "#" + targets[name]
    if name in tracked:
        kind = "blob"
    else:
        check(any(f.startswith(name + "/") for f in tracked), f"missing {name} from {path}")
        kind = "tree"
    return f"{REPO}{kind}/{revision}/{name}" + ("#" + parts.fragment if parts.fragment else "")


def excerpt(text, row):
    start, stop = int(row["begin"]), int(row["end"])
    lines = text.splitlines()
    anchors = [line.strip() for line in lines]
    key = row["anchor"]
    head, end = f"// ANCHOR: {key}", f"// ANCHOR_END: {key}"
    check(anchors.count(head) == anchors.count(end) == 1 and
          anchors.index(head) + 1 < start <= stop <= anchors.index(end), f"bad excerpt {row}")
    return textwrap.dedent("\n".join(lines[start - 1:stop])).strip("\n")


def verify_diagnostic(row, source, expected):
    """Compile the pinned standalone failure and require every conflicting use in view."""
    with TemporaryDirectory() as out:
        result = subprocess.run(
            ["rustc", "+1.88.0", "--edition=2024", "--error-format=json",
             "--emit=metadata", "--out-dir", out, "-"],
            text=True, input=source, capture_output=True)
    errors = [msg for msg in map(json.loads, result.stderr.splitlines())
              if msg["level"] == "error" and (msg["code"] or msg["spans"])]
    check(result.returncode == 1 and len(errors) == 1 and
          (errors[0]["code"] or {}).get("code") == expected,
          f"wrong diagnostic for {row['lesson']}")
    spans = errors[0]["spans"]
    check(any(s["is_primary"] for s in spans) and all(
        s["file_name"] == "<anon>" and int(row["begin"]) <= s["line_start"]
        <= s["line_end"] <= int(row["end"]) for s in spans),
        f"diagnostic outside excerpt {row['lesson']}")


def verify_inventory(rows, inventory, data):
    check(set(rows) == set(inventory), "missing or unexpected listing ID")
    for lesson, spec in inventory.items():
        row = rows[lesson]
        check((row["file"], row["anchor"], row["role"]) ==
              (spec["path"], spec["anchor"], spec["class"]), f"listing identity {lesson}")
        fixture = data.get(spec["fixture"], "")
        marker = spec["check"]
        check(fixture.count(marker) == 1, f"missing or ambiguous test for {lesson}")
        if spec["fixture"].endswith(".rs"):
            # The pinned Rust fixtures use unconditional, parameterless tests.
            check(f"\n#[test]\n{marker}() {{" in fixture and
                  not re.search(r"#\s*\[\s*(?:ignore|cfg|cfg_attr)\b", fixture),
                  f"disabled or changed Rust test for {lesson}")
        text = data[row["file"]]
        digest = hashlib.sha256(excerpt(text, row).encode()).hexdigest()
        check(digest == spec["sha256"], f"wrong excerpt for {lesson}")
        check((row["role"] == "Expected compiler error") == (spec["error"] != "-"),
              f"missing diagnostic classification {lesson}")


def code_positions(pdf):
    # Raw text loses leading spaces. Poppler's word boxes preserve the
    # indentation independently of the terminal width used by -layout.
    xml = ET.fromstring(run("pdftotext", "-bbox", pdf, "-"))
    for page in xml.findall(".//{*}page"):
        for _, group in groupby(page.findall(".//{*}word"), key=lambda w: w.get("yMin")):
            words = list(group)
            word = words[0]
            x = float(word.get("xMin"))
            pitch = (float(word.get("xMax")) - x) / len(word.text)
            yield "".join(w.text for w in words), x, pitch


def check_layout(checks, positions):
    # Ignore blank rows and the shared left margin, never relative indentation.
    rows = deque(positions)
    for kind, source in checks:
        if kind != "pre":
            continue
        lines = [line for line in source.splitlines() if line.strip()]
        if not lines:
            continue
        tokens = [compact(line) for line in lines]
        while rows and not all(i < len(rows) and rows[i][0] == word
                               for i, word in enumerate(tokens)):
            rows.popleft()
        check(bool(rows), f"missing PDF block {source[:70]!r}")
        origin = None
        for line in lines:
            _, x, pitch = rows.popleft()
            indent = len(line) - len(line.lstrip(" "))
            margin = x - pitch * indent
            if origin is None:
                origin = margin
            check(abs(margin - origin) < 0.3, f"changed indentation {line!r}")


def cover(numbers, revision):
    strokes = []
    for i in range(128):
        t = i / 127
        level = (0.1 + 0.9 * math.sin(math.pi*t)) * math.sin(9*math.pi*t)
        y = 65 - 62*level
        c = "#efbd72" if y > 65 else "#79d5c7"
        strokes.append(f'<path d="M{i*5+2} 65 V{y:.1f}" stroke="{c}" stroke-width="3"/>')
    menu = "".join(f'<a href="#volume{n}"><b>{VOLUMES[n][0]}</b>{ESC(VOLUMES[n][1])}</a>'
                   for n in numbers)
    count = sum(VOLUMES[n][2] for n in numbers)
    return f"""<header id="start">
    <div class="kicker">{("FOUR VOLUMES" if len(numbers) == 4 else "VOLUME " + VOLUMES[numbers[0]][0])} &nbsp; / &nbsp; READING DRAFT</div>
    <div class="title">Rust for the<br>Audio DSP Engineer</div>
    <svg viewBox="0 0 640 130" aria-hidden="true">{''.join(strokes)}</svg>
    <nav>{menu}</nav>
    <p>{count} lessons &nbsp; · &nbsp; <a href="#answers">Worked answers</a></p>
    <div class="credit"><a href="{REPO}commit/{revision}">Source revision {revision[:7]}</a></div>
    </header>"""


class Edition:
    def __init__(self, numbers, revision):
        self.numbers, self.rev = numbers, revision
        self.tracked = {line.split("\t", 1)[1] for line in run("git", "ls-tree", "-r", revision).splitlines()
                        if line.startswith(("100644 blob ", "100755 blob "))}
        self.targets = {}
        self.units, self.answers = {}, {}
        # Batch the small manuscript and lab blobs. Ignore directory and
        # symlink entries, and never unpack an archive over the checkout.
        archive = subprocess.check_output(["git", "archive", "--format=tar", revision,
                                           "book", "foundations", "README.md"])
        with tarfile.open(fileobj=io.BytesIO(archive)) as files:
            self.data = {f.name: files.extractfile(f).read().decode("utf-8") for f in files
                         if f.isfile() and f.name.endswith((".md", ".tsv", ".rs", ".js", ".py", ".cjs"))}
        rows = list(csv.DictReader(self.data["book/edition/excerpts.tsv"].splitlines(), delimiter="\t"))
        self.rows = {r["lesson"]: r for r in rows}
        check(len(self.rows) == len(rows), "duplicate excerpt")
        reference = committed("tools/edition_inventory.tsv", revision)
        inventory = list(csv.DictReader(reference.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE))
        self.inventory = {r["lesson"]: r for r in inventory}
        check(len(inventory) == len(self.inventory), "duplicate inventory ID")
        self.used = set()
        for n in numbers:
            roman, title, count, _ = VOLUMES[n]
            if n == 1:
                names = {p.split("/")[1] for p in self.tracked
                         if re.fullmatch(r"foundations/(?!REPLAY\.md).+\.md", p) and p.count("/") == 1}
                groups = plan(self.data["README.md"], names)
                check(int(groups[-1][1]) == count, "Volume I count")
                check(all(f"I.{i:02}" in self.rows for i in range(3, 27)), "excerpt manifest")
                self.units[n] = {f"foundations/{name}": "lI" + first for first, _, name in groups}
                self.answers[n] = {f"foundations/answers/{name}": "aI" + first for first, _, name in groups}
            else:
                self.units[n] = {f"book/volume-{n}/src/{i:02}.md": f"l{roman}{i:02}"
                                 for i in range(1, count + 1)}
                self.answers[n] = {f"book/volume-{n}/answers.md": f"a{roman}"}
            self.targets.update(self.units[n])
            self.targets.update(self.answers[n])
        self.checks = []

    def read(self, path):
        check(path in self.tracked, f"missing manuscript source {path}")
        doc = document(self.data[path])
        for a in doc.select("a[href]"):
            a["href"] = destination(a["href"], path, self.targets, self.tracked, self.rev)
        return doc

    def listing(self, lesson):
        row = self.rows[lesson]
        path = row["file"]
        self.used.add(lesson)
        code = excerpt(self.data[path], row)
        css = "long" if max(map(len, code.splitlines())) > 82 else "short"
        url = f'{REPO}blob/{self.rev}/{path}#L{row["begin"]}-L{row["end"]}'
        return BeautifulSoup(
            f'<figure class="{css}"><figcaption>{ESC(row["role"])} · '
            f'<a href="{url}">{ESC(Path(path).name)} · {row["begin"]}–{row["end"]}</a></figcaption>'
            f'<pre><code>{ESC(code)}</code></pre></figure>', "html.parser")

    def chapter(self, doc, key, label, css=""):
        for tag in doc.select("h1,h2,h3,h4,p,pre,th,td,li,figcaption"):
            if tag.name == "li" and tag.find(["p", "ul", "ol"]):
                continue
            self.checks.append((tag.name, tag.get_text()))
        marker = "" if css == "lesson" else f'<div class="label">{ESC(label)}</div>'
        return (f'<section class="{css}" id="{key}" data-unit="{ESC(label)}">'
                f'{marker}{doc}</section>')

    def volume(self, n):
        roman, title, count, subtitle = VOLUMES[n]
        chapters, links = [], []
        for path, key in self.units[n].items():
            doc = self.read(path)
            headings = doc.select("h2" if n == 1 else "h1")
            for heading in headings:
                index = len(links) + 1
                code = f"{roman}.{index:02}"
                prefix = code + " · "
                check(heading.get_text().startswith(prefix), f"expected {prefix} in {path}")
                heading["id"] = f"h{roman}{index:02}"
                if n == 1 and index > 2:
                    # Show the relevant lines immediately before the first command.
                    block = heading.find_next(["pre", "h2"])
                    check(block and block.name == "pre", f"missing probe {code}")
                    block.insert_before(self.listing(code))
                elif n > 1 and code in self.rows:
                    first = heading.find_next("p")
                    check(first, f"empty chapter {code}")
                    if code == "III.01":
                        boundary = doc.find("h2", string="Extend the trace")
                        check(boundary is not None, "missing desktop introduction")
                        boundary.insert_before(self.listing(code))
                    else:
                        first.insert_after(self.listing(code))
                text = ESC(heading.get_text()[len(prefix):])
                links.append(f'<a href="#{heading["id"]}"><b>{code}</b>{text}</a>')
            check(headings and (n == 1 or heading["id"][1:] == key[1:]), f"order {path}")
            label = f"Volume {roman}    /    {title}"
            chapters.append(self.chapter(doc, key, label, "unit" if n == 1 else "lesson"))
        check(len(links) == count, f"expected {count} lessons")
        divider = (f'<article class="directory v{n}" id="volume{n}">'
                   f'<div class="kicker">VOLUME {roman} &nbsp; / &nbsp; {count} LESSONS</div>'
                   f'<h1>{ESC(title)}</h1><p>{ESC(subtitle)}</p>'
                   f'<nav>{"".join(links)}</nav><a class="back" href="#start">All volumes</a></article>')
        return divider + "".join(chapters)

    def build(self):
        verify_inventory(self.rows, self.inventory, self.data)
        if 1 in self.numbers:
            for lesson, spec in self.inventory.items():
                if spec["error"] != "-":
                    verify_diagnostic(self.rows[lesson], self.data[spec["path"]], spec["error"])
        parts = [cover(self.numbers, self.rev)]
        parts.append(self.chapter(self.read("book/edition/opening.md"), "intro", "How to read the book"))
        for n in self.numbers:
            if n == 2 or (n == self.numbers[0] and n > 1):
                parts.append(self.chapter(self.read("book/edition/bridge.md"), "trace", "Between volumes"))
            parts.append(self.volume(n))
        expected = {key for key in self.rows if key.split(".")[0] in
                    {VOLUMES[n][0] for n in self.numbers}}
        check(expected == self.used, "unused excerpt")
        if len(self.numbers) == 4:
            parts.append(self.chapter(self.read("book/edition/tour.md"), "tour", "The full render"))
        if 4 in self.numbers:
            parts.append(self.chapter(self.read("book/edition/closing.md"), "closing", "After the last lesson"))
        menu = "".join(f'<a href="#{next(iter(self.answers[n].values()))}"><b>{VOLUMES[n][0]}</b>'
                       f'{ESC(VOLUMES[n][1])}</a>' for n in self.numbers)
        parts.append(f'<article id="answers" class="directory"><div class="kicker">LAB NOTES</div>'
                     f'<h1>Worked answers</h1><p>Compare your reasoning and your edits. '
                     f'Preserve the first prediction, even if you later changed your mind.</p>'
                     f'<nav>{menu}</nav><a class="back" href="#start">All volumes</a></article>')
        for n in self.numbers:
            roman, title, count, _ = VOLUMES[n]
            for path, key in self.answers[n].items():
                doc = self.read(path)
                if n != 1:
                    ids = [h.get_text().split(" ", 1)[0] for h in doc.select("h2")]
                    check(ids == [f"{roman}.{i:02}" for i in range(1, count+1)], f"answers {ids}")
                parts.append(self.chapter(doc, key, f"Answers    /    {roman}", "answers"))
        result = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                  f'<title>{NAME}</title></head><body>{"".join(parts)}</body></html>')
        inspect_links(result)
        return result


def inspect_links(markup):
    doc = BeautifulSoup(markup, "html.parser")
    ids = [t["id"] for t in doc.select("[id]")]
    check(len(set(ids)) == len(ids), "duplicate ID")
    for a in doc.select('a[href^="#"]'):
        check(a["href"][1:] in ids, f"orphan link {a}")


def compact(text):
    return "".join(unicodedata.normalize("NFC", text).replace("\u00ad", "").split())


def verify(pdf, checks, rev):
    pages = run("pdftotext", "-raw", pdf, "-").strip().split("\f")
    check(rev[:7] in pages[0], "cover revision")
    # Poppler can split running titles across lines after the body text.
    lines = [line for page in pages for line in page.partition("RUST FOR AUDIO")[0].splitlines()
             if line.strip() != "•"]
    # Outside list markers can be painted last on a page, mid-paragraph
    # in the reading order. Ignore a trailing run 1., 2., … for prose only.
    prose = []
    for page in pages:
        body = page.partition("RUST FOR AUDIO")[0].splitlines()
        start = len(body)
        while start and re.fullmatch(r"[0-9]+\.", body[start - 1]):
            start -= 1
        count = len(body) - start
        if count >= 2 and body[start:] == [f"{n}." for n in range(1, count + 1)]:
            del body[start:]
        prose.extend(line for line in body if line.strip() != "•" and
                     not line.startswith("DRAFT /"))
    book = compact("".join(prose))
    offset = 0
    code = iter(lines)
    for kind, source in checks:
        needle = compact(source)
        pos = book.find(needle, offset)
        check(pos >= 0, f"missing or reordered {kind} {source[:170]!r}")
        offset = pos + len(needle)
        if kind == "pre":
            for line in source.splitlines():
                if line.strip():
                    check(any(actual.strip() == line.strip() for actual in code),
                          f"changed code or command {line!r}")
    check_layout(checks, code_positions(pdf))
    return len(pages)


def offline(body, revision):
    """Link to a printed file index or escaped, selectable sources in the HTML."""
    prefix = f"{REPO}blob/{revision}/"
    refs = re.compile(r'href="' + re.escape(prefix) + r'([A-Za-z0-9_./-]+)(?:#([a-zA-Z0-9-]+))?"')
    paths = sorted({name for name, _ in refs.findall(body)})
    jump = {}
    index = []
    listing = []
    for i, name in enumerate(paths, 1):
        key = f"file{i}"
        lines = committed(name, revision).splitlines(keepends=True)
        jump[name, ""] = f"src{i}"
        index.append(f'<div id="{key}"><code>{ESC(name)}</code></div>')
        listing.append(f'<article class="source" id="src{i}"><h2>{ESC(name)}</h2>'
                       f'<a href="#{key}">File index</a> · <a href="#start">All volumes</a><pre>')
        for n, line in enumerate(lines, 1):
            anchor = f"src{i}-L{n}"
            if line.startswith("#"):
                jump[name, line.lstrip("# ").strip().lower().replace(" ", "-")] = anchor
            jump[name, f"L{n}"] = anchor
            listing.append(f'<span id="{anchor}">{ESC(line)}</span>')
        listing.append("</pre></article>")
    body = body.replace(f'{REPO}commit/{revision}', "#files").replace(
        f"Source revision {revision[:7]}</a>", f"File index · {revision[:7]}</a>")
    intro = ('<section id="files" class="files" data-unit="File index"><div class="label">'
             'COMPANION PROJECTS</div><h1>File index</h1>')
    results = []
    for web in (True, False):
        def replace(match):
            name, fragment = match.groups()
            first = (fragment or "").partition("-L")[0]
            check((name, first) in jump, f"unknown source anchor {name}#{fragment}")
            target = jump[name, first] if web else f"file{paths.index(name)+1}"
            return f'href="#{target}"'

        converted = refs.sub(replace, body)
        check(revision not in converted, "unresolved revision link")
        if web:
            guide = "<p>Open a file below. Use Back to return to your reading position.</p>"
            rows = "".join(f'<a href="#src{i}">{row}</a>' for i, row in enumerate(index, 1))
        else:
            guide = ("<p>Find each path inside the kit’s <strong>source</strong> folder. "
                     "The HTML reader includes the text of every file listed here.</p>")
            rows = "".join(index)
        extra = intro + guide + rows + "</section>" + ("".join(listing) if web else "")
        result = converted.replace("</body>", extra + "</body>")
        inspect_links(result)
        results.append(result)
    return results


def publish(numbers, portable=False):
    rev = run("git", "rev-parse", "HEAD").strip()
    check(not run("git", "status", "--porcelain"), "use a clean checkout")
    check(OUT.resolve() == Path.cwd() / OUT, "redirected output")
    OUT.mkdir(parents=True, exist_ok=True)
    stem = "Rust-for-Audio" if len(numbers) == 4 else "Volume-" + VOLUMES[numbers[0]][0]
    if portable:
        stem += "-offline"
    paths = [OUT / (stem + ext) for ext in (".html", ".pdf", ".sha256")]
    for path in paths:
        path.unlink(missing_ok=True)
    edition = Edition(numbers, rev)
    body = edition.build()
    style = committed("tools/edition.css", rev).replace("REVISION", rev[:7])
    web_body, print_body = offline(body, rev) if portable else (body, body)
    markup = standalone(web_body, style)
    print(f"Rendering {stem} from {rev}", flush=True)
    with TemporaryDirectory(dir=OUT) as work:
        web, pdf, sums = [Path(work) / path.name for path in paths]
        web.write_text(markup, encoding="utf-8")
        book = HTML(string=standalone(with_notice(print_body), style)).render()
        for i, page in enumerate(book.pages, 1):
            for box in page._page_box.descendants():
                if hasattr(box, "text"):
                    check(box.position_x + box.width < page.width - 35 and
                          box.position_y + box.height < page.height - 15,
                          f"overflow on page {i} {box.text[:60]}")
        book.write_pdf(pdf)
        verify_fonts(pdf)
        count = verify(pdf, edition.checks, rev)
        sums.write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n"
                                for f in (web, pdf)))
        for draft, final in zip((web, pdf, sums), paths):
            draft.replace(final)
    print(f"{count} pages, {len(edition.checks)} text checks. See {OUT}/{stem}.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--volume", type=int, choices=range(1, 5))
    parser.add_argument("--offline", action="store_true", help="embed local sources in HTML and index them in print")
    args = parser.parse_args()
    publish([args.volume] if args.volume else [1, 2, 3, 4], args.offline)
