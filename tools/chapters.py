"""Build the per-volume mdBook reading sites from the same lesson sources."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from edition import Edition, VOLUMES, OUT, check, destination, run


def stage(edition, n, project):
    source = project / "src"
    source.mkdir()
    roman, title, _, _ = VOLUMES[n]
    (project / "book.toml").write_text(f"""[book]
title = "Volume {roman} · {title}"
language = "en"
src = "src"

[output.html]
no-section-label = true

[output.html.playground]
runnable = false
""", encoding="utf-8")
    pages = {"book/edition/opening.md": "intro"}
    if n > 1:
        pages["book/edition/bridge.md"] = "bridge"
    pages.update(edition.units[n])
    if n == 4:
        pages["book/edition/closing.md"] = "closing"
    pages.update(edition.answers[n])
    summary = ["# Contents", ""]
    for path, key in pages.items():
        def resolve(match):
            url = destination(match.group(1), path, pages, edition.tracked, edition.rev)
            return "](" + (url[1:] + ".md" if url.startswith("#") else url) + ")"

        text = edition.data[path]
        check("{{#" not in text, f"unexpected preprocessor in {path}")
        title = text.splitlines()[0].removeprefix("# ")
        summary.append(f"- [{title}]({key}.md)")
        page = re.sub(r"\]\(([^)]+)\)", resolve, text)
        (source / f"{key}.md").write_text(page, encoding="utf-8")
    (source / "SUMMARY.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    return pages


def main():
    check(run("mdbook", "--version").strip() == "mdbook v0.4.52", "expected mdBook 0.4.52")
    check(not run("git", "status", "--porcelain"), "use a clean checkout")
    check(OUT.resolve() == Path.cwd() / OUT, "redirected output")
    OUT.mkdir(exist_ok=True, parents=True)
    edition = Edition([1, 2, 3, 4], run("git", "rev-parse", "HEAD").strip())
    # mdBook replaces its output tree. Never point it at a caller-supplied path.
    with TemporaryDirectory(dir=OUT) as scratch:
        dest = OUT / "chapters"
        check(not dest.exists(), "move target/edition/chapters aside before rebuilding")
        root = Path(scratch)
        for n in VOLUMES:
            stage_dir = root / f"src{n}"
            stage_dir.mkdir()
            pages = stage(edition, n, stage_dir)
            volume = root / "chapters" / f"volume-{n}"
            subprocess.run(["mdbook", "build", str(stage_dir), "-d", str(volume.absolute())], check=True)
            subprocess.run(["mdbook", "test", str(stage_dir)], check=True)
            for key in pages.values():
                check((volume / f"{key}.html").stat().st_size > 0, f"missing {key}")
        (root / "chapters").rename(dest)
    print("Four mdBook sites built at", dest, "for", edition.rev)


if __name__ == "__main__":
    main()
