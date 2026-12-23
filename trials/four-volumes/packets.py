"""Assemble and read back two private trial packets. Use a fresh output directory."""
import hashlib
import io
from pathlib import Path
import re
import subprocess
import zipfile

from bs4 import BeautifulSoup

from reading_copy import BOOK, OUT, build
from forms import forms

HERE = Path(__file__).resolve().parent


def require(ok, what):
    if not ok:
        raise ValueError(what)


def packet(label, items):
    data = dict(items)
    data["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(value).hexdigest()}  {path}\n"
        for path, value in sorted(items.items())).encode()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, value in data.items():
            archive.writestr(f"{label}/{name}", value)
    with zipfile.ZipFile(output) as archive:
        require(archive.testzip() is None, label)
        for name, value in data.items():
            require(archive.read(f"{label}/{name}") == value, name)
    print(label, len(data), "files")
    return output.getvalue()


def sources():
    raw = subprocess.check_output(["git", "archive", "--format=zip", BOOK])
    with zipfile.ZipFile(io.BytesIO(raw)) as tree:
        require(tree.comment.decode() == BOOK, "revision")
        files = {f.filename: tree.read(f) for f in tree.infolist() if not f.is_dir()}
    doc = BeautifulSoup((OUT / "Book.html").read_text(), "html.parser")
    require(BOOK[:7] in doc.header.get_text(), "wrong reader")
    require(not doc.select("section.answers, #answers"), "answer section")
    linked = {a.h2.get_text(): a.pre.get_text() for a in doc.select("article.source")}
    require(len(linked) == 117, "embedded source count")
    for path, text in linked.items():
        require(files[path].decode() == text, path)
    reader = set(linked) | {"rust-toolchain.toml", "tools/pilot-preflight.sh",
                            "pilot/README.md", "foundations/answers/check_borrow.rs"}
    for path in files:
        if path.startswith(("foundations/", "book/", "tests/f07/desktop/")):
            if path.startswith("foundations/answers/") or path.endswith(".md"):
                continue
            if path == "book/volume-2/verify.sh":  # Instructor harness needs solutions.
                continue
            if path.endswith(("/solution.rs", "/wrong.rs", "/REPLAY.md")):
                continue
            reader.add(path)
    withheld = {"foundations/REPLAY.md", *(f"book/volume-{n}/README.md" for n in (2, 3, 4))}
    require(not reader.intersection(withheld), "instructor evidence in reader set")
    for path in reader:
        if path != "foundations/answers/check_borrow.rs":
            require(not re.search(r"/(answers[./]|solution[s./]|wrong\.rs)", path), path)
    for block in doc.select("section pre.bash"):
        text = block.get_text()
        subprocess.run(["bash", "-n"], text=True, input=text, check=True)
        for dependency in re.findall(r'\$PACKET/([^"]+)', text):
            name = str(Path("foundations", dependency).resolve().relative_to(Path.cwd()))
            require(name in reader or any(k.startswith(name + "/") for k in reader), dependency)
    finish = {"tools/tour.py", "rust-toolchain.toml", "foundations/harbor_check.py",
              "foundations/answers/workspace.toml", "foundations/answers/harbor.rs"}
    finish.update(p for p in files if p.startswith((
        "book/tour/", "book/volume-2/engine/", "book/volume-3/desk/",
        "book/volume-4/lab/", "foundations/library/dsp/", "foundations/harbor/")))
    finish.add("book/volume-3/lab.cjs")
    return tuple({"source/" + k: files[k] for k in sorted(paths)}
                 for paths in (reader, finish))


def assemble(reference):
    reader, finish = sources()
    for name in ("Book.html", "Book.pdf"):
        reader[name] = (OUT / name).read_bytes()
    for name in ("START-HERE.md", "START-HERE.pdf", "Record.md", "Record.pdf", "Record.csv"):
        reader[name] = (OUT / name).read_bytes()
    staff = {name: (OUT / name).read_bytes() for name in
             ("FACILITATOR.md", "FACILITATOR.pdf", "Scores.csv")}
    staff["Finish.zip"] = packet("Finish", finish)
    manifest = reference / "Rust-for-Audio-offline.sha256"
    for ext in ("html", "pdf"):
        path = reference / ("Rust-for-Audio-offline." + ext)
        data = path.read_bytes()
        require(hashlib.sha256(data).hexdigest() + "  " + path.name in
                manifest.read_text().splitlines(), "reference digest")
        text = (data.decode() if ext == "html" else
                subprocess.check_output(["pdftotext", "-f", "1", "-l", "1",
                                         "-raw", path, "-"], text=True))
        require(BOOK[:7] in text, "wrong reference book")
        staff["Debrief." + ext] = data
    for label, data in (("Reader", reader), ("Facilitator", staff)):
        (OUT / (label + ".zip")).write_bytes(packet(label, data))


if __name__ == "__main__":
    import sys
    require(len(sys.argv) == 2, "pass the merged checkout's target/edition directory")
    require(not OUT.exists(), "move old trial output aside")
    build()
    forms(HERE)
    assemble(Path(sys.argv[1]))
