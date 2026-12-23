"""Inventory the private draft's font inputs and verify embedded subsets."""
import hashlib
import html
from pathlib import Path
import re
import subprocess

# Names emitted by WeasyPrint with the reader stylesheets.
FACES = {
    "DejaVu-Sans": "DejaVu Sans:style=Book",
    "DejaVu-Sans-Bold": "DejaVu Sans:style=Bold",
    "DejaVu-Sans-Mono": "DejaVu Sans Mono:style=Book",
    "DejaVu-Serif": "DejaVu Serif:style=Book",
    "DejaVu-Serif-Bold": "DejaVu Serif:style=Bold",
    "DejaVu-Serif-Italic": "DejaVu Serif:style=Italic",
}


def with_notice(markup):
    notice = Path(__file__).with_name("dejavu-notice.txt").read_text(encoding="utf-8")
    return markup.replace("</body>", (
        '<section data-unit="Font notice"><h1>Font notice</h1>'
        '<p>This private draft embeds subsets of DejaVu typefaces.</p>'
        '<pre style="font-size:8pt;line-height:1.32">' + html.escape(notice) +
        '</pre></section></body>'))


def subsets(report):
    names = set()
    for line in report.splitlines()[2:]:
        fields = line.split()
        if not fields:
            continue
        name = re.sub(r"^[A-Z]{6}\+", "", fields[0])
        if name not in FACES or fields[-5:-2] != ["yes", "yes", "yes"]:
            raise ValueError(f"unexpected PDF font or embedding flags: {line}")
        names.add(name)
    if not names:
        raise ValueError("no embedded fonts")
    return names


def verify_fonts(path):
    def capture(*args):
        return subprocess.check_output(args, text=True).strip()

    names = subsets(capture("pdffonts", path))
    if "Bitstream Vera is a trademark" not in capture("pdftotext", "-raw", path, "-"):
        raise ValueError("missing DejaVu notice")
    for name in sorted(names):
        face = FACES[name]
        font = Path(capture("fc-match", "-f", "%{file}", face))
        version = capture("fc-match", "-f", "%{fontversion}", face)
        digest = hashlib.sha256(font.read_bytes()).hexdigest()
        print(f"{name} · {font.name} · fontversion {version} · SHA-256 {digest}")
    print(capture("dpkg-query", "-W", "fonts-dejavu*"))
