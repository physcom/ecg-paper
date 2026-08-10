"""
Build journal-ready DOCX and PDF from the Web-of-Science-format ECG papers.

Reads   : EKG_WoS_Paper_RU.md, EKG_WoS_Paper_KG.md
Writes  : EKG_WoS_Paper_RU.docx / .pdf, EKG_WoS_Paper_KG.docx / .pdf

Formatting follows the layout most CIS journals indexed in Web of Science
(ESCI) ask for: A4, Times New Roman, single-column, justified body with a
1.25 cm first-line indent, tables with a caption paragraph above them, and
a front-matter block (UDC / author / affiliation / dates) centred at the top.

Requires: python-docx, and Microsoft Word (via pywin32) for the PDF step.
Run with the ML conda environment:

    C:\\Users\\<user>\\.conda\\envs\\ML\\python.exe generate_wos_papers.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent

PAPERS = [
    ("EKG_WoS_Paper_RU.md", "EKG_WoS_Paper_RU"),
    ("EKG_WoS_Paper_KG.md", "EKG_WoS_Paper_KG"),
]

# ---------------------------------------------------------------- style knobs
BODY_FONT = "Times New Roman"
MONO_FONT = "Consolas"
BODY_PT = 12
TABLE_PT = 10
CODE_PT = 9.5
TITLE_PT = 14
H2_PT = 12.5
H3_PT = 12
LINE_SPACING = 1.15
FIRST_INDENT = Cm(1.25)

MARGIN_TOP = Cm(2.0)
MARGIN_BOTTOM = Cm(2.0)
MARGIN_LEFT = Cm(2.5)
MARGIN_RIGHT = Cm(2.0)

INLINE = re.compile(
    r"(\*\*.+?\*\*"        # bold
    r"|\*[^*]+?\*"          # italic
    r"|`[^`]+?`"            # inline code
    r"|<sub>.+?</sub>"      # subscript
    r"|<sup>.+?</sup>)"     # superscript
)
ORDERED = re.compile(r"^(\d+)\.\s+(.*)$")
BULLET = re.compile(r"^[-*]\s+(.*)$")


def set_run_font(run, name: str, size_pt: float) -> None:
    """Set a font on every script slot so Cyrillic renders with the same face."""
    run.font.name = name
    run.font.size = Pt(size_pt)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def add_inline(paragraph, text: str, size_pt: float = BODY_PT) -> None:
    """Render a line of markdown inline markup into runs of `paragraph`."""
    for token in INLINE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            run.bold = True
            set_run_font(run, BODY_FONT, size_pt)
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, MONO_FONT, size_pt - 1.5)
        elif token.startswith("<sub>"):
            run = paragraph.add_run(token[5:-6])
            run.font.subscript = True
            set_run_font(run, BODY_FONT, size_pt)
        elif token.startswith("<sup>"):
            run = paragraph.add_run(token[5:-6])
            run.font.superscript = True
            set_run_font(run, BODY_FONT, size_pt)
        elif token.startswith("*") and token.endswith("*"):
            run = paragraph.add_run(token[1:-1])
            run.italic = True
            set_run_font(run, BODY_FONT, size_pt)
        else:
            run = paragraph.add_run(token)
            set_run_font(run, BODY_FONT, size_pt)


def new_paragraph(doc, *, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=None,
                  before=0, after=6, spacing=LINE_SPACING):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = indent
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    return p


def add_rule(doc) -> None:
    """A thin horizontal rule for the `---` separators of the source."""
    p = new_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=8)
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "BFBFBF")
    pbdr.append(bottom)
    p._element.get_or_add_pPr().append(pbdr)


def shade_cell(cell, hex_fill: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_fill)
    cell._tc.get_or_add_tcPr().append(shd)


def set_table_autofit(table) -> None:
    """Let Word size columns to their content instead of splitting evenly."""
    tbl_pr = table._tbl.tblPr

    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "autofit")

    width = tbl_pr.find(qn("w:tblW"))
    if width is None:
        width = OxmlElement("w:tblW")
        tbl_pr.append(width)
    width.set(qn("w:w"), "5000")     # 100% of the text column
    width.set(qn("w:type"), "pct")


def parse_alignment(sep_row: list[str]) -> list:
    aligns = []
    for spec in sep_row:
        spec = spec.strip()
        if spec.startswith(":") and spec.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif spec.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
    return aligns


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def add_table(doc, rows: list[str]) -> None:
    header = split_row(rows[0])
    aligns = parse_alignment(split_row(rows[1]))
    body = [split_row(r) for r in rows[2:]]
    ncols = len(header)
    aligns = (aligns + [WD_ALIGN_PARAGRAPH.LEFT] * ncols)[:ncols]

    table = doc.add_table(rows=1, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    set_table_autofit(table)

    for idx, text in enumerate(header):
        cell = table.rows[0].cells[idx]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        add_inline(p, text, TABLE_PT)
        for run in p.runs:          # header is bold regardless of source markup
            run.bold = True
        shade_cell(cell, "EDEDED")

    for record in body:
        cells = table.add_row().cells
        for idx in range(ncols):
            text = record[idx] if idx < len(record) else ""
            cells[idx].text = ""
            p = cells[idx].paragraphs[0]
            p.paragraph_format.alignment = aligns[idx]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            add_inline(p, text, TABLE_PT)

    new_paragraph(doc, after=6, spacing=1.0)


def add_code_block(doc, lines: list[str]) -> None:
    for line in lines:
        p = new_paragraph(doc, align=WD_ALIGN_PARAGRAPH.LEFT, after=0, spacing=1.0)
        p.paragraph_format.left_indent = Cm(0.75)
        run = p.add_run(line if line else " ")
        set_run_font(run, MONO_FONT, CODE_PT)
        run.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    new_paragraph(doc, after=4, spacing=1.0)


def configure_page(doc) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = MARGIN_TOP
    section.bottom_margin = MARGIN_BOTTOM
    section.left_margin = MARGIN_LEFT
    section.right_margin = MARGIN_RIGHT

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(BODY_PT)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), BODY_FONT)


def build_docx(md_path: Path, docx_path: Path) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    configure_page(doc)

    in_front_matter = True   # everything before the first "## " heading
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()

        # ---- fenced code block
        if line.startswith("```"):
            block, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, block)
            continue

        # ---- table
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            if len(rows) >= 2:
                add_table(doc, rows)
            continue

        # ---- blank
        if not line.strip():
            i += 1
            continue

        # ---- horizontal rule
        if re.fullmatch(r"-{3,}", line.strip()):
            add_rule(doc)
            i += 1
            continue

        # ---- headings
        if line.startswith("### "):
            in_front_matter = False
            p = new_paragraph(doc, align=WD_ALIGN_PARAGRAPH.LEFT, before=10, after=4)
            add_inline(p, f"**{line[4:].strip()}**", H3_PT)
            for run in p.runs:
                run.italic = True
            i += 1
            continue

        if line.startswith("## "):
            in_front_matter = False
            p = new_paragraph(doc, align=WD_ALIGN_PARAGRAPH.LEFT, before=14, after=6)
            add_inline(p, f"**{line[3:].strip().upper()}**", H2_PT)
            i += 1
            continue

        if line.startswith("# "):
            p = new_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=10)
            add_inline(p, f"**{line[2:].strip()}**", TITLE_PT)
            i += 1
            continue

        # ---- lists
        m = ORDERED.match(line.strip())
        if m:
            p = new_paragraph(doc, after=3)
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.55)
            add_inline(p, f"{m.group(1)}. {m.group(2)}")
            i += 1
            continue

        m = BULLET.match(line.strip())
        if m and not line.strip().startswith("**"):
            p = new_paragraph(doc, after=3)
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            add_inline(p, f"\u2014 {m.group(1)}")
            i += 1
            continue

        # ---- ordinary paragraph: gather soft-wrapped source lines
        chunk = []
        while i < len(lines) and lines[i].strip() and not re.match(
            r"^(#{1,3} |\||```|-{3,}$|\d+\.\s|[-*]\s)", lines[i].strip()
        ):
            chunk.append(lines[i].strip())
            i += 1
        if not chunk:
            i += 1
            continue

        if in_front_matter:
            p = new_paragraph(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
        else:
            indent = None if chunk[0].startswith("**") else FIRST_INDENT
            p = new_paragraph(doc, indent=indent, after=6)

        for n, part in enumerate(chunk):
            if n:
                p.add_run().add_break()
            add_inline(p, part)

    doc.save(docx_path)
    print(f"  DOCX  {docx_path.name}")


def docx_to_pdf(pairs: list[tuple[Path, Path]]) -> None:
    """Convert with Microsoft Word (best fidelity for Cyrillic + tables)."""
    import win32com.client

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for docx_path, pdf_path in pairs:
            document = word.Documents.Open(str(docx_path), ReadOnly=True)
            try:
                document.ExportAsFixedFormat(
                    OutputFileName=str(pdf_path),
                    ExportFormat=17,          # wdExportFormatPDF
                    OpenAfterExport=False,
                    OptimizeFor=0,            # wdExportOptimizeForPrint
                    CreateBookmarks=1,        # from headings
                    DocStructureTags=True,
                )
                print(f"  PDF   {pdf_path.name}  ({document.ComputeStatistics(2)} pages)")
            finally:
                document.Close(SaveChanges=0)
    finally:
        word.Quit()


def main() -> int:
    pairs = []
    for md_name, stem in PAPERS:
        md_path = BASE / md_name
        if not md_path.exists():
            print(f"missing source: {md_path}", file=sys.stderr)
            return 1
        docx_path = BASE / f"{stem}.docx"
        print(f"{md_name}")
        build_docx(md_path, docx_path)
        pairs.append((docx_path, BASE / f"{stem}.pdf"))

    docx_to_pdf(pairs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
