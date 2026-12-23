"""Build the foundations reading draft from the committed project index."""
import hashlib
import html
import math
import posixpath
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata
from urllib.parse import urljoin, urlsplit

from pdf_assets import verify_fonts, with_notice
from bs4 import BeautifulSoup
from weasyprint import HTML, CSS

REPO = "https://github.com/tap/rust-for-audio/"
ROOT = Path("foundations")
PDF = Path("target/reader/Rust-for-Audio.pdf")
WEB = PDF.with_suffix(".html")
INDEX = re.compile(r"^\d+\. \[I\.(\d\d)(?:–(\d\d))? · .+?\]\(foundations/(\w+\.md)\)$", re.M)
LESSON = re.compile(r"I\.(\d\d) · (.+)")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def run(*args):
    return subprocess.check_output(args, text=True)


def committed(path, revision):
    entry = run("git", "ls-tree", revision, "--", path)
    check(entry.startswith(("100644 blob ", "100755 blob ")), f"not a regular file: {path}")
    return run("git", "show", f"{revision}:{path}")


def plan(index, files):
    groups = [(start, end or start, name) for start, end, name in INDEX.findall(index)]
    check(groups and groups[0][2] == "README.md", "missing start")
    number = 1
    included = set()
    for start, end, name in groups:
        check(number == int(start) <= int(end), f"gap or overlap at {name}")
        check(name not in included, f"repeated module {name}")
        included.add(name)
        number = int(end) + 1
    check(included == set(files), "lesson files and project index disagree")
    return groups


def destination(url, sections, revision):
    if url in sections:
        return "#" + sections[url]
    parts = urlsplit(url)
    if parts.scheme == "https" and parts.hostname:
        return url
    check(not parts.scheme and not parts.netloc and not parts.query and
          re.fullmatch(r"[A-Za-z0-9_./-]+", parts.path) and
          not parts.path.startswith("/"), f"invalid link {url}")
    relative = posixpath.normpath(f"foundations/{parts.path}")
    check(relative != ".." and not relative.startswith("../"), f"outside repository: {url}")
    check(run("git", "ls-tree", revision, "--", relative).startswith(("100644 blob ", "100755 blob ")),
          f"not tracked: {relative}")
    return urljoin(f"{REPO}blob/{revision}/foundations/", url)


def render_module(source, start, end, sections, revision):
    converted = subprocess.check_output(
        ["pandoc", "-f", "gfm-raw_html", "-t", "html5", "--no-highlight", "--wrap=none"],
        input=source, text=True)
    doc = BeautifulSoup(converted, "html.parser")
    check(len(doc.find_all("h1")) == 1 and not doc.find("img"), "expected one text module")
    headings = []
    for heading in doc.find_all("h2"):
        match = LESSON.fullmatch(heading.get_text())
        check(match, "invalid lesson heading")
        number, title = match.groups()
        heading["id"] = f"lesson{number}"
        headings.append((number, title))
    check([int(n) for n, _ in headings] == list(range(int(start), int(end) + 1)),
          f"lesson headings disagree with I.{start}–{end}")
    for link in doc.select("a[href]"):
        link["href"] = destination(link["href"], sections, revision)
    for block in doc.select("pre.bash code"):
        # Bash can continue after &&. Keep the following command on one line.
        block.string = re.sub(
            r'^(cargo \+1\.88\.0 run --locked --offline --bin tone(?: --release)?'
            r'(?: > \w+\.txt)? &&) (python3 "\$PACKET/verify\.py" \w+(?: < \w+\.txt)?)$',
            r'\1\n\2', block.get_text(), flags=re.M)
    return doc, headings


def waveform():
    lines = []
    for i in range(117):
        t = i / 116
        y = (0.15 + 0.85 * math.sin(math.pi*t)**0.8) * math.sin(6*math.pi*t) * 32
        color = "#0d7776" if y > 0 else "#a24721"
        lines.append(f'<line x1="{i*5+2}" x2="{i*5+2}" y1="39" y2="{39-y:.2f}" '
                     f'stroke="{color}" stroke-width="2.6"/>')
    return '<svg aria-hidden="true" viewBox="0 0 585 78">' + "".join(lines) + "</svg>"


def book(groups, revision):
    sections = {name: "unit" + start for start, _, name in groups}
    contents, modules, checks = [], [], []
    for start, end, name in groups:
        doc, headings = render_module(committed(ROOT / name, revision), start, end, sections, revision)
        for n, title in headings:
            contents.append(f'<a class="toc" href="#lesson{n}"><b>I.{n}</b>{html.escape(title)}</a>')
        label = f"LESSON &nbsp; I.{start}" if start == end else f"LESSONS &nbsp; I.{start} – {end}"
        modules.append(f'<section id="{sections[name]}"><span class="label">'
                       f'{label}</span>{doc}</section>')
        for tag in doc.select("h1,h2,h3,p,pre,th,td,li"):
            if tag.name == "li" and tag.find("p"):
                continue  # Loose list items already have paragraph checks.
            checks.append((tag.name, tag.get_text()))
    last = groups[-1][1]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Rust for the Audio DSP Engineer · I.01–{last}</title></head><body>
<article><span class="label">RUST FOR THE AUDIO DSP ENGINEER &nbsp; / &nbsp; VOLUME I</span>
<div class="title">Rust &amp; Sound</div>
<div class="deck">Foundations &nbsp; / &nbsp; I.01–{last} &nbsp; / &nbsp; Reader draft</div>
{waveform()}<nav>{''.join(contents)}</nav>
<div class="notes"><strong>Pull request previews are untrusted.</strong> Run commands only from a trusted,
independently reviewed checkout. Start with I.01 for a fresh project.<br>
<a href="{REPO}blob/{revision}/foundations/README.md">Open the lesson sources</a> &nbsp; · &nbsp;
<a href="{REPO}commit/{revision}">Revision {revision[:7]}</a></div></article>
{''.join(modules)}</body></html>""", checks


def normalized(text):
    return "".join(unicodedata.normalize("NFC", text).split())


def verify(pages, checks, revision):
    check(revision[:7] in pages[0], "wrong cover revision")
    # Poppler versions differ on whether the running titles occupy two or
    # more lines. Remove only the known margin text and standalone bullets.
    content = []
    for page in pages[1:]:
        text = page.partition("RUST & SOUND / FOUNDATIONS")[0]
        content.extend(line for line in text.splitlines() if line.strip() != "•")
    body = normalized("".join(content))
    lines = iter(content)
    for kind, fragment in checks:
        expected = normalized(fragment)
        _, found, rest = body.partition(expected)
        if not found:
            offset = max(0, body.find(expected[:24]))
            nearby = body[offset:offset + len(expected) + 30]
            raise ValueError(f"missing or reordered {kind}: {expected!r}, extracted {nearby!r}")
        body = rest
        if kind == "pre":
            for line in fragment.splitlines():
                if line.strip():
                    check(any(candidate.strip() == line.strip() for candidate in lines),
                          f"command lost spacing or wrapped: {line}")


def standalone(markup, style):
    viewport = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    return markup.replace("</head>", f"{viewport}<style>{style}</style></head>", 1)


def build(source=None):
    check(PDF.parent.resolve() == Path.cwd() / PDF.parent, "redirected output")
    PDF.parent.mkdir(parents=True, exist_ok=True)
    PDF.unlink(missing_ok=True)
    WEB.unlink(missing_ok=True)
    builder = run("git", "rev-parse", "HEAD").strip()
    revision = source or builder
    check(re.fullmatch("[0-9a-f]{40}", revision) and
          run("git", "cat-file", "-t", revision).strip() == "commit", "expected a full commit ID")
    check(not run("git", "status", "--porcelain"), "use a clean checkout")
    tracked = run("git", "ls-tree", "--name-only", f"{revision}:foundations").splitlines()
    names = {name for name in tracked if name.endswith(".md")} - {"REPLAY.md"}
    groups = plan(committed("README.md", revision), names)
    markup, checks = book(groups, revision)
    style = committed("tools/reader.css", builder).replace("REVISION", revision[:7])
    document = HTML(string=with_notice(markup)).render(stylesheets=[CSS(string=style)])
    for i, page in enumerate(document.pages, 1):
        for box in page._page_box.descendants():
            if hasattr(box, "text"):
                check(box.position_x + box.width < page.width - 55 and
                      box.position_y + box.height < page.height - 18, f"overflow on page {i}")
    with TemporaryDirectory(dir=PDF.parent) as scratch:
        draft = Path(scratch) / PDF.name
        document.write_pdf(draft)
        verify_fonts(draft)
        pages = run("pdftotext", "-raw", draft, "-").strip().split("\f")
        verify(pages, checks, revision)
        web = Path(scratch) / WEB.name
        web.write_text(standalone(markup, style), encoding="utf-8")
        draft.replace(PDF)
        web.replace(WEB)
    print(f"{PDF} · {revision} · I.01–{groups[-1][1]} · {len(pages)} pages")
    print("SHA-256", hashlib.sha256(PDF.read_bytes()).hexdigest())


if __name__ == "__main__":
    build(*sys.argv[1:])
