"""Build the foundations reading draft from the committed project index."""
import hashlib
import html
import math
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
from weasyprint import HTML, CSS

REPO = "https://github.com/tap/rust-for-audio/"
ROOT = Path("foundations")
PDF = Path("target/reader/Rust-for-Audio.pdf")
INDEX = re.compile(r"^\d+\. \[I\.(\d\d)–(\d\d) · .+?\]\(foundations/(\w+\.md)\)$", re.M)
LESSON = re.compile(r"I\.(\d\d) · (.+)")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def run(*args):
    return subprocess.check_output(args, text=True)


def plan(index, files):
    groups = INDEX.findall(index)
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
    target = (ROOT / parts.path).resolve()
    relative = target.relative_to(Path.cwd())
    check(target.is_file() and not (ROOT / parts.path).is_symlink(), f"missing {url}")
    run("git", "ls-files", "--error-unmatch", "--", relative)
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
            r'(?: > \w+\.txt)? &&) (python3 "\$PACKET/verify\.py" \w+(?: < \w+\.txt)?)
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
        doc, headings = render_module((ROOT / name).read_text(), start, end, sections, revision)
        for n, title in headings:
            contents.append(f'<a class="toc" href="#lesson{n}"><b>I.{n}</b>{html.escape(title)}</a>')
        modules.append(f'<section id="{sections[name]}"><span class="label">'
                       f'LESSONS &nbsp; I.{start} – {end}</span>{doc}</section>')
        for tag in doc.select("h1,h2,p,pre,th,td,li"):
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
<div class="notes">Each lesson builds on the same Cargo project. Select a lesson above to begin.
Follow the links for source files, worked answers and replay notes.<br>
<a href="{REPO}blob/{revision}/foundations/README.md">Open the lesson sources</a> &nbsp; · &nbsp;
<a href="{REPO}commit/{revision}">Revision {revision[:7]}</a></div></article>
{''.join(modules)}</body></html>""", checks


def normalized(text):
    return "".join(unicodedata.normalize("NFC", text).split())


def verify(pages, checks, revision):
    check(revision[:7] in pages[0], "wrong cover revision")
    # Skip repeated page furniture, normalizing only whitespace and Unicode composition.
    body = normalized("".join("\n".join(page.strip().splitlines()[:-2]) for page in pages[1:]))
    lines = iter(line for page in pages[1:] for line in page.strip().splitlines()[:-2])
    for kind, fragment in checks:
        _, found, body = body.partition(normalized(fragment))
        check(found, f"missing or reordered text near {fragment[:65]!r}")
        if kind == "pre":
            for line in fragment.splitlines():
                if line.strip():
                    check(any(candidate.strip() == line.strip() for candidate in lines),
                          f"command lost spacing or wrapped: {line}")


def build():
    PDF.parent.mkdir(parents=True, exist_ok=True)
    draft = PDF.with_suffix(".tmp")
    PDF.unlink(missing_ok=True)
    revision = run("git", "rev-parse", "HEAD").strip()
    check(not run("git", "status", "--porcelain"), "use a clean checkout")
    names = {p.name for p in ROOT.glob("*.md")} - {"REPLAY.md"}
    groups = plan(Path("README.md").read_text(), names)
    markup, checks = book(groups, revision)
    style = Path("tools/reader.css").read_text().replace("REVISION", revision[:7])
    document = HTML(string=markup).render(stylesheets=[CSS(string=style)])
    for i, page in enumerate(document.pages, 1):
        for box in page._page_box.descendants():
            if hasattr(box, "text"):
                check(box.position_x + box.width < page.width - 55 and
                      box.position_y + box.height < page.height - 18, f"overflow on page {i}")
    document.write_pdf(draft)
    pages = run("pdftotext", "-raw", draft, "-").strip().split("\f")
    verify(pages, checks, revision)
    draft.replace(PDF)
    print(f"{PDF} · {revision} · I.01–{groups[-1][1]} · {len(pages)} pages")
    print("SHA-256", hashlib.sha256(PDF.read_bytes()).hexdigest())


if __name__ == "__main__":
    build()
,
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
        doc, headings = render_module((ROOT / name).read_text(), start, end, sections, revision)
        for n, title in headings:
            contents.append(f'<a class="toc" href="#lesson{n}"><b>I.{n}</b>{html.escape(title)}</a>')
        modules.append(f'<section id="{sections[name]}"><span class="label">'
                       f'LESSONS &nbsp; I.{start} – {end}</span>{doc}</section>')
        checks.extend(tag.get_text() for tag in doc.select("h1,h2,p,pre,th,td"))
    last = groups[-1][1]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Rust for the Audio DSP Engineer · I.01–{last}</title></head><body>
<article><span class="label">RUST FOR THE AUDIO DSP ENGINEER &nbsp; / &nbsp; VOLUME I</span>
<div class="title">Rust &amp; Sound</div>
<div class="deck">Foundations &nbsp; / &nbsp; I.01–{last} &nbsp; / &nbsp; Reader draft</div>
{waveform()}<nav>{''.join(contents)}</nav>
<div class="notes">Each lesson builds on the same Cargo project. Select a lesson above to begin.
Follow the links for source files, worked answers and replay notes.<br>
<a href="{REPO}blob/{revision}/foundations/README.md">Open the lesson sources</a> &nbsp; · &nbsp;
<a href="{REPO}commit/{revision}">Revision {revision[:7]}</a></div></article>
{''.join(modules)}</body></html>""", checks


def normalized(text):
    return "".join(unicodedata.normalize("NFC", text).split())


def verify(pages, checks, revision):
    check(revision[:7] in pages[0], "wrong cover revision")
    # Skip repeated page furniture, normalizing only whitespace and Unicode composition.
    body = normalized("".join("\n".join(page.strip().splitlines()[:-2]) for page in pages[1:]))
    for fragment in checks:
        _, found, body = body.partition(normalized(fragment))
        check(found, f"missing or reordered text near {fragment[:65]!r}")


def build():
    PDF.parent.mkdir(parents=True, exist_ok=True)
    draft = PDF.with_suffix(".tmp")
    PDF.unlink(missing_ok=True)
    revision = run("git", "rev-parse", "HEAD").strip()
    check(not run("git", "status", "--porcelain"), "use a clean checkout")
    names = {p.name for p in ROOT.glob("*.md")} - {"REPLAY.md"}
    groups = plan(Path("README.md").read_text(), names)
    markup, checks = book(groups, revision)
    style = Path("tools/reader.css").read_text().replace("REVISION", revision[:7])
    document = HTML(string=markup).render(stylesheets=[CSS(string=style)])
    for i, page in enumerate(document.pages, 1):
        for box in page._page_box.descendants():
            if hasattr(box, "text"):
                check(box.position_x + box.width < page.width - 55 and
                      box.position_y + box.height < page.height - 18, f"overflow on page {i}")
    document.write_pdf(draft)
    pages = run("pdftotext", "-raw", draft, "-").strip().split("\f")
    verify(pages, checks, revision)
    draft.replace(PDF)
    print(f"{PDF} · {revision} · I.01–{groups[-1][1]} · {len(pages)} pages")
    print("SHA-256", hashlib.sha256(PDF.read_bytes()).hexdigest())


if __name__ == "__main__":
    build()
