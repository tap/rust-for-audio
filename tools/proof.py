"""Build and verify the F08 experiment from the repository root."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from bs4 import BeautifulSoup
from matplotlib.figure import Figure
from weasyprint import HTML

BOOK = Path("book/volume-1")
OUTPUT = Path("target/f08")
SITE = OUTPUT / "html"
PDF = OUTPUT / "gain.pdf"

# Independent contract for this single chapter, in reading order.
# ID, class, source, anchor, expected test or diagnostic.
LISTINGS = [
    ("G1", "rust", "examples/gain/src/main.rs", "half_level", "preserves_sign_and_halves_peak"),
    ("G2", "rust,compile_fail", "exercises/ownership/moved.rs", "moved", "E0382"),
    ("G3", "rust", "solutions/ownership/borrowed.rs", "borrowed", "[0.5, -0.5]"),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    return subprocess.check_output(args, text=True)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_sources():
    chapter = (BOOK / "src/gain.md").read_text()
    includes = re.findall(r"^```(rust[^\n]*)\n(.+?)\n```$", chapter, re.M | re.S)
    require(len(includes) == len(LISTINGS), "unexpected listing count")
    sources = {}
    for (kind, include), (key, expected, name, anchor, _) in zip(includes, LISTINGS):
        path = Path(name)
        reference = os.path.relpath(path, BOOK / "src")
        directive = "{{#include " + reference + ":" + anchor + "}}"
        require((kind, include) == (expected, directive), f"{key}: wrong include or class")
        source = path.read_text()
        start = f"// ANCHOR: {anchor}\n"
        end = f"// ANCHOR_END: {anchor}\n"
        require(source.count(start) == source.count(end) == 1, f"{key}: ambiguous anchor")
        excerpt, found, _ = source.split(start)[1].partition(end)
        require(found and excerpt.strip(), f"{key}: invalid anchor range")
        sources[key] = excerpt.rstrip("\n")
    return sources


def check_diagnostic(path):
    result = subprocess.run(
        ["rustc", "--edition=2024", "--error-format=json", path, "--out-dir", OUTPUT],
        text=True, capture_output=True,
    )
    (OUTPUT / "diagnostic.jsonl").write_text(result.stderr)
    errors = [json.loads(line) for line in result.stderr.splitlines()]
    primary = [e for e in errors if e["level"] == "error" and (e["code"] or e["spans"])]
    require(result.returncode == 1 and len(primary) == 1, "G2: expected one error")
    error = primary[0]
    locations = [(s["file_name"], s["line_start"], s["column_start"])
                 for s in error["spans"] if s["is_primary"]]
    require(error["code"] and error["code"]["code"] == LISTINGS[1][4]
            and locations == [(str(path), 6, 15)], "G2: wrong cause or teaching span")


def check_gain():
    test = LISTINGS[0][4]
    tests = run("cargo", "test", "--locked", "--offline", "-p", "gain", "--", "--list")
    require(f"tests::{test}: test" in tests.splitlines(), "G1: missing target test")
    run("cargo", "test", "--locked", "--offline", "-p", "gain")
    output = run("cargo", "run", "--quiet", "--locked", "--offline", "-p", "gain")
    frames, processed = [json.loads(line) for line in output.splitlines()]
    require(frames == [0, .5, 1, .5, 0, -.5, -1, -.5, 0], "G1: unexpected stimulus")
    require(processed == [0, .25, .5, .25, 0, -.25, -.5, -.25, 0], "G1: wrong gain")
    (OUTPUT / "samples.json").write_text(json.dumps([frames, processed]) + "\n")
    return frames, processed


def check_repair():
    with tempfile.TemporaryDirectory() as work:
        subprocess.run(["rustc", "--edition=2024", "--error-format=json", LISTINGS[2][2],
                        "--out-dir", work], check=True, capture_output=True)
        repaired = run(Path(work) / "borrowed")
    require(repaired.splitlines() == [LISTINGS[2][4]] * 2, "G3: repair changed the data")


def plot(frames, processed):
    figure = Figure(figsize=(7.4, 2.35), layout="constrained")
    axis = figure.subplots()
    axis.set_axisbelow(True)
    axis.grid(axis="y", color="#d2dfe4", linewidth=.8)
    axis.spines[:].set_visible(False)
    axis.tick_params(length=0, pad=6, colors="#426174")
    axis.plot(frames, "o--", label="Input", color="#445675", markersize=5)
    axis.plot(processed, "s-", label="Output", color="#058473", linewidth=2, markersize=5)
    axis.set(xticks=range(len(frames)), yticks=[-1, -.5, 0, .5, 1],
             xlabel="Frame index", ylabel="Amplitude (FS)")
    axis.legend(loc="upper right", ncols=2, frameon=False, fontsize=9)
    figure.savefig(SITE / "gain.png", dpi=180)


def check_pdf(path, sources):
    pages = run("pdftotext", "-layout", path, "-").strip().split("\f")
    require(len(pages) == 2, "expected two proof pages")
    for key, source in sources.items():
        page = pages[0 if key == "G1" else 1]
        # Poppler adds the page margin and removes blank code lines.
        lines = [line for line in source.splitlines() if line]
        extracted = [line.rstrip() for line in page.splitlines() if line.strip()]
        starts = [i for i, line in enumerate(extracted) if line.lstrip() == lines[0]]
        for i in starts:
            offset = len(extracted[i]) - len(lines[0])
            if extracted[i:i+len(lines)] == [" " * offset + line for line in lines]:
                break
        else:
            raise ValueError(f"{key}: stale or altered PDF listing")


def build():
    require(run("mdbook", "--version").strip() == "mdbook v0.4.52", "wrong mdBook")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sources = check_sources()
    frames, processed = check_gain()
    check_diagnostic(Path(LISTINGS[1][2]))
    check_repair()
    run("mdbook", "test", BOOK)
    run("mdbook", "build", BOOK, "--dest-dir", SITE.resolve())
    plot(frames, processed)
    article = BeautifulSoup((SITE / "gain.html").read_text(), "html.parser").main
    blocks = article.select("pre code.language-rust")
    require(len(article.select("pre code")) == len(sources) + 3, "unexpected code block")
    require(len(blocks) == len(sources), "missing HTML listings")
    for block, (key, source) in zip(blocks, sources.items()):
        require(block.get_text().rstrip("\n") == source, f"{key}: HTML differs from source")
    figure = article.find("img", src="gain.png")
    require(figure and figure.get("alt"), "missing plot or alternative text")
    HTML(string=str(article), base_url=str(SITE.resolve()) + "/").write_pdf(
        PDF, stylesheets=[str(SITE / "proof.css")])
    check_pdf(PDF, sources)
    evidence = {
        "commit": run("git", "rev-parse", "HEAD").strip(),
        "tree": run("git", "rev-parse", "HEAD^{tree}").strip(),
        "dirty": bool(run("git", "status", "--porcelain")),
        "target": run("rustc", "-vV").strip(),
        "listings": LISTINGS,
        "inputs": {name: digest(name) for name in run(
            "git", "ls-files", "Cargo.*", "rust-toolchain.toml", "book", "examples",
            "exercises", "solutions", "tools", ".github/workflows").splitlines()},
        "tools": {name: digest(run("rustup", "which", name).strip())
                  for name in ["rustc", "cargo"]},
        "outputs": {str(p.relative_to(OUTPUT)): digest(p)
                    for p in [PDF, OUTPUT / "samples.json", OUTPUT / "diagnostic.jsonl",
                              *sorted(f for f in SITE.rglob("*") if f.is_file())]},
    }
    evidence["tools"]["mdbook"] = digest(shutil.which("mdbook"))
    evidence["tools"]["requirements"] = digest("tools/requirements.txt")
    (OUTPUT / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"G1–G3 passed. See {SITE}/gain.html and {PDF}")


if __name__ == "__main__":
    build()
