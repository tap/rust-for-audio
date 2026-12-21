"""Build and verify the F08 experiment from the repository root."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image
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
    commands = re.findall(r"^```sh\n(.+?)\n```$", chapter, re.M | re.S)
    require(len(commands) == len(COMMANDS), "unexpected command count")
    for key, block in zip(COMMANDS, commands):
        require(block == COMMANDS[key], f"{key}: printed command drift")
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


HEADINGS = {"G1": "Runnable · G1", "G2": "Compile-fail · G2", "G3": "Repair · G3"}
COMMANDS = {
    "G1": "cargo run --locked --offline -p gain\ncargo test --locked --offline -p gain",
    "G2": "rustc --edition=2024 exercises/ownership/moved.rs --out-dir target",
    "G3": "rustc --edition=2024 solutions/ownership/borrowed.rs --out-dir target\n./target/borrowed",
}
CAPTION = "Peak check. At frames 2 and 6, input peaks of +1 and −1 FS become +0.5 and −0.5 FS."
BOOK_INPUTS = [BOOK / name for name in ("book.toml", "proof.css", "src/SUMMARY.md", "src/gain.md")]
BOOK_INPUTS += [Path(row[2]) for row in LISTINGS]


def compile_error(path, output_dir):
    result = subprocess.run(
        ["rustc", "--edition=2024", "--error-format=json", path, "--out-dir", output_dir],
        text=True, capture_output=True,
    )
    (Path(output_dir) / "diagnostic.jsonl").write_text(result.stderr)
    errors = [json.loads(line) for line in result.stderr.splitlines()]
    primary = [e for e in errors if e["level"] == "error" and (e["code"] or e["spans"])]
    require(result.returncode == 1 and len(primary) == 1, "G2: expected one error")
    return primary[0]


def check_diagnostic(path):
    # The complete example and the standalone excerpt must teach the same move.
    error = compile_error(path, OUTPUT)
    data = path.read_bytes()
    start, end = b"// ANCHOR: moved\n", b"// ANCHOR_END: moved\n"
    require(data.startswith(start) and data.endswith(end), "G2: hidden setup outside anchor")
    excerpt = data[len(start):-len(end)]

    def check_span(item, filename, offset):
        spans = [(s["byte_start"] - offset, s["byte_end"] - offset, s["is_primary"])
                 for s in item["spans"] if s["file_name"] == str(filename)]
        require(item["code"] and item["code"]["code"] == LISTINGS[1][4]
                and item["message"] == "borrow of moved value: `samples`"
                and sorted(spans) == [(20, 27, False), (66, 73, False), (115, 126, True)]
                and len(item["spans"]) == 3 and len(excerpt) >= 126
                and excerpt[66:73] == b"samples" and excerpt[115:126] == b"{samples:?}",
                "G2: wrong cause or teaching span")

    check_span(error, path, len(start))
    # This fixed teaching pair is reviewed as text, including the Vec type.
    # Refresh this digest and the relative spans together after editorial review.
    require(hashlib.sha256(excerpt).hexdigest() ==
            "42b65316f40e8515256e1abfcf10a17ee45b4801ba5ac97db6fba1c381b88888",
            "G2: unexpected change to reviewed vector example")
    with tempfile.TemporaryDirectory() as work:
        standalone = Path(work) / "excerpt.rs"
        standalone.write_bytes(excerpt)
        check_span(compile_error(standalone, work), standalone, 0)


def check_gain():
    name = "tests::" + LISTINGS[0][4]
    for profile, flags in (("debug", []), ("release", ["--release"])):
        test = [*COMMANDS["G1"].splitlines()[1].split(), "--bin", "gain", *flags]
        result = run(*test, "--", "--exact", name)
        require(f"test {name} ... ok" in result.splitlines(),
                f"G1: missing target test or skipped in {profile}")
        output = run(*COMMANDS["G1"].splitlines()[0].split(), *flags)
        frames, processed = [json.loads(line) for line in output.splitlines()]
        require(frames == [0, .5, 1, .5, 0, -.5, -1, -.5, 0], "G1: unexpected stimulus")
        require(processed == [0, .25, .5, .25, 0, -.25, -.5, -.25, 0],
                f"G1: wrong gain in {profile}")
    (OUTPUT / "samples.json").write_text(json.dumps([frames, processed]) + "\n")
    return frames, processed


def check_repair():
    with tempfile.TemporaryDirectory() as work:
        subprocess.run(["rustc", "--edition=2024", "--error-format=json", LISTINGS[2][2],
                        "--out-dir", work], check=True, capture_output=True)
        repaired = run(Path(work) / "borrowed")
    require(repaired.splitlines() == [LISTINGS[2][4]] * 2, "G3: repair changed the data")
    # Offset 66 is the checked move span in G2. Compare bytes, changing
    # only the surrounding marker names and this single code position.
    moved = Path(LISTINGS[1][2]).read_bytes()
    body = moved.removeprefix(b"// ANCHOR: moved\n").removesuffix(b"// ANCHOR_END: moved\n")
    expected = (b"// ANCHOR: borrowed\n" + body[:66] + b"&" + body[66:]
                + b"// ANCHOR_END: borrowed\n")
    require(body[66:73] == b"samples" and Path(LISTINGS[2][2]).read_bytes() == expected,
            "G3: expected only the shared borrow edit")


def replay_commands():
    # Execute the reviewed argv only. Never evaluate shell from the manuscript.
    for line in COMMANDS["G1"].splitlines():
        run(*line.split())
    result = subprocess.run(COMMANDS["G2"].split(), text=True, capture_output=True)
    require(result.returncode == 1 and "error[E0382]" in result.stderr, "G2: printed command")
    build, launch = COMMANDS["G3"].splitlines()
    run(*build.split())
    require(run(*launch.split()).splitlines() == [LISTINGS[2][4]] * 2, "G3: printed command")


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


def check_visible_traces(path):
    # Check page pixels after compositing, not just the embedded PNG. This
    # geometry belongs to the reviewed A4 stylesheet and nine-frame G1 plot.
    raster = subprocess.check_output([
        "pdftoppm", "-singlefile", "-scale-to", "1630", "-png", str(path)])
    with Image.open(io.BytesIO(raster)) as page:
        require(page.size == (1153, 1630) and page.mode == "RGB", "G1: unexpected PDF raster")
        pixels = np.asarray(page)

    # Search for ONE baseline to tolerate vertical shifts in the preceding text.
    # At this scale x advances 96.5 px per frame and full scale spans 107 px
    # from zero. The traces share their zero crossings, so check frames where
    # both are individually visible. Allow for resampling and antialiasing.
    def marker(x, y, color):
        patch = pixels[y-12:y+13, x-12:x+13].astype(np.int16)
        matches = np.all(np.abs(patch - color) <= 16, axis=2)
        return np.count_nonzero(matches) >= 24

    def visible(zero):
        for frame, level in ((2, 1), (6, -1), (1, .5), (3, .5), (5, -.5), (7, -.5)):
            x = round(229 + 96.5 * frame)
            if not (marker(x, zero - round(107 * level), (68, 86, 117)) and
                    marker(x, zero - round(53.5 * level), (5, 132, 115))):
                return False
        return True

    require(any(visible(zero) for zero in range(790, 1041, 2)),
            "G1: input and half-gain traces must be visible in the PDF")


def check_pdf(path, sources):
    pages = run("pdftotext", "-layout", path, "-").strip().split("\f")
    require(len(pages) == 2, "expected two proof pages")
    require(CAPTION in " ".join(pages[0].split()), "G1: missing PDF peak caption")
    images = run("pdfimages", "-list", path)
    require(re.search(r"^\s*1\s+\d+\s+image\s+1332\s+423\b", images, re.M),
            "G1: missing PDF plot")
    check_visible_traces(path)
    for page, keys in zip(pages, (["G1"], ["G2", "G3"])):
        # This print stylesheet indents only code. Compare every indented
        # line under its own heading, including the terminal commands.
        sections = re.split(r"(?m)^(Runnable · G1|Compile-fail · G2|Repair · G3)", page)
        require(sections[1::2] == [HEADINGS[k] for k in keys], "wrong PDF headings")
        require(not re.search(r'(?m)^ +\S', sections[0]), 'unexpected code before heading')
        for key, body in zip(keys, sections[2::2]):
            lines = [line.rstrip() for line in body.splitlines()[1:] if line.strip()]
            code = [line for line in lines if line.startswith(" ")]
            expected = [line for line in sources[key].splitlines() if line]
            expected += COMMANDS[key].splitlines()
            indent = len(code[0]) - len(code[0].lstrip()) if code else 0
            require(code == [" " * indent + line for line in expected],
                    f"{key}: stale or altered PDF listing or command")


def build_book():
    # Only the reviewed manuscript and listing files cross into mdBook.
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        for path in BOOK_INPUTS:
            require(path.resolve() == Path.cwd() / path, f"unexpected link: {path}")
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, root / path)
        run("mdbook", "test", root / BOOK)
        run("mdbook", "build", root / BOOK, "--dest-dir", SITE.resolve())


def verify_assets():
    expected = set(Path("tools/html-assets.txt").read_text().splitlines())
    actual = set()
    for path in SITE.rglob("*"):
        require(not path.is_symlink(), "unexpected asset link")
        if not path.is_dir():
            require(path.is_file(), "unexpected asset type")
            actual.add(str(path.relative_to(SITE)))
    require(actual == expected, f"unexpected or missing assets: {actual ^ expected}")


def check_html(article, sources):
    blocks = article.select("pre code")
    require(len(blocks) == 2 * len(sources), "unexpected code block")
    for i, (key, source) in enumerate(sources.items()):
        rust, shell = blocks[i*2:i*2+2]
        require("language-rust" in rust["class"] and
                ("compile_fail" in rust["class"]) == (key == "G2")
                and rust.get_text().rstrip("\n") == source, f"{key}: HTML differs from source")
        require("language-sh" in shell["class"] and
                shell.get_text().rstrip("\n") == COMMANDS[key], f"{key}: HTML command drift")
    figure = article.find("img", src="gain.png")
    require(figure and figure.get("alt") and CAPTION in article.get_text(),
            "G1: missing plot, alternative or peak caption")


def build():
    require(run("mdbook", "--version").strip() == "mdbook v0.4.52", "wrong mdBook")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sources = check_sources()
    run("git", "ls-files", "--error-unmatch", *BOOK_INPUTS)
    frames, processed = check_gain()
    check_diagnostic(Path(LISTINGS[1][2]))
    check_repair()
    replay_commands()
    build_book()
    plot(frames, processed)
    article = BeautifulSoup((SITE / "gain.html").read_text(), "html.parser").main
    check_html(article, sources)
    HTML(string=str(article), base_url=str(SITE.resolve()) + "/").write_pdf(
        PDF, stylesheets=[str(SITE / "proof.css")])
    check_pdf(PDF, sources)
    verify_assets()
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
