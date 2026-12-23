"""Typeset role-separated sheets from the same ordered task IDs."""
import csv
import re
import subprocess

from bs4 import BeautifulSoup
from weasyprint import HTML

from pdf_assets import verify_fonts, with_notice
from reading_copy import BOOK, OUT, check

STYLE = """
@page { size:A4; margin:19mm 18mm;
 @top-left{content:"RUST FOR AUDIO    /    READING TRIAL"; font:bold 8pt "DejaVu Sans"; color:#136960}
 @top-right{content:"ROLE";font:bold 8pt "DejaVu Sans";color:#933c20}
 @bottom-left{content:"PRIVATE    /    BOOK 9260f69";font:8pt "DejaVu Sans";color:#51606c}
 @bottom-right{content:counter(page) "    /    " counter(pages);font:bold 9pt "DejaVu Sans";color:#933c20}}
body{font:10.2pt/1.38 "DejaVu Sans";color:#163447;margin:0}
p,li{margin:0 0 2.7mm;orphans:3;widows:3}
li{break-inside:avoid}
ul,ol{margin:0;padding-left:6mm}
h1,h2,h3{margin:4mm 0 2.5mm;line-height:1.2;break-after:avoid;color:#106966}
h1{margin-top:0;font: bold 19pt/1.2 "DejaVu Serif"}
h2{color:#953f1d;font-size:14pt}
h3{font-size:11pt;border-top:1pt solid #84afaf;padding-top:3mm}
pre,blockquote{border-left:2pt solid #167568;background:#edf6f5;padding:2.7mm 4mm;
 margin:2mm 0 3mm;break-inside:avoid}
em{font-family:"DejaVu Serif"}
code,pre{font:9pt/1.28 "DejaVu Sans Mono";white-space:pre-wrap}
blockquote p{margin:0}
section,h1:not(:first-child),.new{break-before:page}
article{break-inside:avoid}
article li{font-size:9pt;list-style:none;margin:0;height:14mm;border-bottom:.5pt solid #bccacc}
article ul{padding-left:0}
article h3{margin-bottom:2mm}
article{height:80mm}
.long li{height:24mm}
table{width:100%;border-collapse:collapse;font:9.2pt/1.28 "DejaVu Sans"}
th,td{text-align:left;vertical-align:top;padding:1.75mm 2mm;border-bottom:.6pt solid #a0beba}
th{background:#184555;color:white}
td:first-child{white-space:nowrap;color:#006c64;font-weight:bold}
tr{break-inside:avoid}
"""


def render(name, role, text):
    (OUT / (name + ".md")).write_text(text, encoding="utf-8")
    body = subprocess.check_output(["pandoc", "-f", "gfm-raw_html", "-t", "html5",
                                    "--wrap=none", "--no-highlight"], input=text, text=True)
    doc = BeautifulSoup(body, "html.parser")
    for h in doc.select("h2"):
        if h.get_text() in ("Keep your project across sessions", "Score the first attempt"):
            h["class"] = "new"
    for h in doc.select("h3"):
        panel = doc.new_tag("article")
        listing = h.find_next_sibling("ul")
        h.wrap(panel)
        panel.append(listing)
    if name == "Record":
        for h in doc.select("h1"):
            h.find_next_sibling("ul")["class"] = "long"
    page = '<html lang="en"><style>' + STYLE.replace("ROLE", role) + '</style><body>'
    result = HTML(string=with_notice(page + str(doc) + "</body></html>")).render()
    for i, sheet in enumerate(result.pages, 1):
        for b in sheet._page_box.descendants():
            if hasattr(b, "text"):
                check(b.position_x + b.width < sheet.width - 42 and
                      b.position_y + b.height < sheet.height - 15, f"{name} overflow {i}")
    pdf = OUT / (name + ".pdf")
    result.write_pdf(pdf)
    verify_fonts(pdf)
    print(name, len(result.pages), "pages")


def forms(source):
    with (source / "criteria.tsv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    ids = [f"{v}.{i:02}" for v, count in zip(("I", "II", "III", "IV"), (26, 20, 30, 34))
           for i in range(1, count + 1)]
    expected = ids[:26] + ["I.26", "Bridge"] + ids[26:] + ["Tour", "Review"]
    check([row["lesson"] for row in rows] == expected, "trial order")
    doc = BeautifulSoup((OUT / "Book.html").read_text(), "html.parser")
    check([a.b.get_text() for a in doc.select('.directory a[href^="#h"]')] == ids, "book order")
    tasks = [s.get_text()[5] for s in doc.select("strong")
             if re.fullmatch(r"Task [A-Z][.]", s.get_text())]
    check([r["task"] for r in rows[2:27]] == tasks, "Volume I tasks")
    for staff in (False, True):
        filename = "Scores.csv" if staff else "Record.csv"
        fields = ["Attempt", "Round", "Book", "Lesson", "Task", "Prompt"]
        if staff:
            fields += ["Criterion", "Outcome", "Revision and retest"]
        fields += ["Prediction and reason", "Edit and result", "Error and repair",
                   "First unclear term or step", "Help or dependency", "Active minutes", "Next step"]
        with (OUT / filename).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(fields)
            for r in rows:
                values = ["", "", BOOK[:7], r["lesson"], r["task"], r["prompt"]]
                if staff:
                    values.append(r["criterion"])
                writer.writerow(values + [""] * (len(fields) - len(values)))
    record = """# My private reading record

Book 9260f69 · 114 entries. Use the same project through Volume I.
Keep first attempts intact. Add space for extra probes or breaks as needed.
Leave unreached entries blank. Use no identifying details.

- Random code and round
- C++ and DSP background, previous Rust, web and pilot experience
- Platform, architecture, shell, browser and reading format
- Rust, Cargo, Python, g++, binutils and Node versions
- Setup time, preflight, first obstacle, recovery and setup help
- Break log · last task, next step and whether the same files resumed
- Handoffs · saved outputs, Fold revision, session text retained and working folder

"""
    rubric = (source / "FACILITATOR.md").read_text(encoding="utf-8")
    rubric += "\n# Evidence by task\n\nUse with each printed task and its transfer questions.\n\n"
    rubric += "| ID | Look for |\n|---|---|\n"
    for r in rows:
        key = r["lesson"] + (" " + r["task"] if r["task"] != "-" else "")
        record += f"""### {key} · {r['prompt']}

- First prediction and reason
- Edit or command, observed result, error and repair
- Unclear term or step, help used and dependency
- Active minutes, stopping point and next step

"""
        rubric += "| " + key + " | " + r["criterion"].replace("|", "\\|") + " |\n"
    record += """# Debrief before opening answers

- Which sentence first left you guessing? What would fix it?
- Which failure helped you learn? How did you diagnose it?
- Which connection between the four projects was hardest to make?
- Did you lose work when resuming? Which folder or step mattered?
- What would you shorten or expand? Give a lesson ID.
- Which claim could you now defend with an observation? Which remains open?
- What may the facilitator retain? What should be removed?
"""
    render("START-HERE", "READER", (source / "START-HERE.md").read_text(encoding="utf-8"))
    render("FACILITATOR", "FACILITATOR ONLY", rubric)
    render("Record", "PRIVATE RECORD", record)
