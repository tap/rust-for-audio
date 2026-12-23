"""Build the private reading copy, leaving worked answers for the debrief."""
from pathlib import Path
import hashlib

from bs4 import BeautifulSoup
from weasyprint import HTML

from edition import Edition, check, committed, inspect_links, offline, standalone, verify
from pdf_assets import verify_fonts, with_notice

BOOK = "9260f699388d45d1e11ebb7f939d379a2d1b93a5"
OUT = Path("target/four-volume-trial")


class Trial(Edition):
    def chapter(self, doc, key, label, css=""):
        if css != "answers":
            for link in doc.select("a[href]"):
                href = link["href"]
                if href.startswith("#a"):
                    link.replace_with(link.get_text() + " (at debrief)")
                if href.endswith("/foundations/REPLAY.md"):
                    link.replace_with("Replay notes withheld until debrief")
                if any(href.endswith(f"/book/volume-{n}/README.md") for n in (2, 3, 4)):
                    suffix = (" below" if link.get_text() == "complete checks"
                              else " (see START-HERE)")
                    link.replace_with(link.get_text() + suffix)
        if key == "intro":
            p = next(p for p in doc.select("p") if "The worked answers" in p.get_text())
            p.string = p.get_text().replace(
                "The worked answers are at the back, so you can try an edit without seeing "
                "its solution first.", "Leave worked answers for the facilitator debrief.")
            check("facilitator debrief" in p.get_text(), "opening changed")
        if key == "tour":
            notice = doc.new_tag("p")
            notice.string = ("Trial pause. Save your IV.34 record. Ask for Finish.zip and "
                             "use its fresh source directory for this lab.")
            doc.h1.insert_after(notice)
        body = super().chapter(doc, key, label, css)
        if key == "closing":
            self.body_checks = list(self.checks)
        return body


def build():
    trial = Trial([1, 2, 3, 4], BOOK)
    doc = BeautifulSoup(trial.build(), "html.parser")
    doc.select_one("#answers").decompose()
    for node in doc.select("section.answers"):
        node.decompose()
    for link in doc.select('a[href^="#a"]'):
        if link["href"] == "#answers":
            link.string = "Private reading trial"
        link.unwrap()
    body = str(doc)
    inspect_links(body)
    check(len(doc.select('.directory a[href^="#h"]')) == 110, "lesson count")
    check(len(doc.select("figure")) == 49, "excerpt count")
    web, paper = offline(body, BOOK)
    for bad in ("foundations/answers/", "exercises/solution.rs", "exercises/wrong.rs"):
        check(bad not in paper, f"answer reference {bad}")
    style = committed("tools/edition.css", BOOK).replace("REVISION", BOOK[:7])
    OUT.mkdir(parents=True, exist_ok=True)
    html, pdf = [OUT / ("Book." + ext) for ext in ("html", "pdf")]
    html.write_text(standalone(web, style), encoding="utf-8")
    reading = HTML(string=standalone(with_notice(paper), style)).render()
    for i, page in enumerate(reading.pages, 1):
        for box in page._page_box.descendants():
            if hasattr(box, "text"):
                check(box.position_x + box.width < page.width - 35 and
                      box.position_y + box.height < page.height - 15, f"overflow {i}")
    reading.write_pdf(pdf)
    verify_fonts(pdf)
    pages = verify(pdf, trial.body_checks, BOOK)
    print(pages, "pages,", len(trial.body_checks), "text checks")
    for f in (html, pdf):
        print(f, hashlib.sha256(f.read_bytes()).hexdigest())


if __name__ == "__main__":
    build()
