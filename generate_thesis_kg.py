"""Build the Kyrgyz master's thesis EKG_Dissertation_Manas_KG.docx (+ .pdf) in the KTMU format.

Layout follows the KTMU thesis writing guideline and an approved Kyrgyz thesis of the same
institute: A4; margins top 4, left 3.5, bottom 3, right 2.5 cm; Times New Roman 12; 1.5 line
spacing; 1.25 cm first-line indent; main headings centred in capitals; table titles above, figure
captions below ("1.1-таблица.", "1.1-сүрөт."); page numbers bottom right, counted from the cover
but printed from page 3.

Page order: cover, inner cover, КАБЫЛ АЛУУ ЖАНА ЧЕЧИМ, ЭТИКАЛЫК БИЛДИРҮҮ, КИРИШ СӨЗ, GENİŞ ÖZET,
КЫСКАЧА МАЗМУНУ, АННОТАЦИЯ, SUMMARY, МАЗМУНУ, ТАБЛИЦАЛАР, СҮРӨТТӨР, КОД БӨЛҮГҮ, КЫСКАРТУУЛАР,
КИРИШҮҮ, chapters 1-4, КОРУТУНДУ, КОЛДОНУЛГАН АДАБИЯТТАР ТИЗМЕСИ, ТИРКЕМЕЛЕР.

Text lives in thesis_kg_front.py, thesis_kg_ch12.py and thesis_kg_ch34.py. Word (through COM)
fills the table of contents and the lists of tables, figures and code, then writes the PDF.

    python generate_thesis_kg_figures.py
    python generate_thesis_kg.py
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import thesis_kg_ch12 as CH12
import thesis_kg_ch34 as CH34
import thesis_kg_front as FR
from generate_final_reports import add_page_number, fmt, set_cell_borders, set_font

HERE = Path(__file__).resolve().parent
FIG_DIRS = [HERE / "docs" / "figures", HERE]
OUT = HERE / "EKG_Dissertation_Manas_KG.docx"
FONT = "Times New Roman"
TEXT_WIDTH_CM = 15.0
TABLES = {**CH12.TABLES, **CH34.TABLES}
BODY = CH12.BODY + CH34.BODY


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------

def para(doc, text="", *, size=12, bold=False, italic=False, align="justify", before=6, after=0,
         spacing=1.5, indent=None, keep_next=False, page_break=False):
    p = doc.add_paragraph()
    if text:
        set_font(p.add_run(text), size=size, bold=bold, italic=italic)
    fmt(p, before=before, after=after, spacing=spacing, indent=indent, align=align, keep_next=keep_next)
    if page_break:
        p.paragraph_format.page_break_before = True
    return p


def add_field(p, instr, placeholder: str | None = "", size=12):
    """Complex field; a TC field gets no result part so it prints nothing."""
    def fld(kind):
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
        return el

    run = p.add_run()
    set_font(run, size=size)
    run._r.append(fld("begin"))
    run = p.add_run()
    set_font(run, size=size)
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    run._r.append(it)
    if placeholder is not None:
        run = p.add_run()
        run._r.append(fld("separate"))
        run = p.add_run(placeholder)
        set_font(run, size=size)
    run = p.add_run()
    run._r.append(fld("end"))


def tc_entry(p, text, table_id):
    add_field(p, f'TC "{text.replace(chr(34), "”")}" \\f {table_id} \\l 1', placeholder=None)


def style_headings(doc):
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    rpr = normal.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)
    for level, (align, before, after, brk) in {
        1: (WD_ALIGN_PARAGRAPH.CENTER, 0, 24, True),
        2: (WD_ALIGN_PARAGRAPH.LEFT, 18, 6, False),
        3: (WD_ALIGN_PARAGRAPH.LEFT, 12, 6, False),
    }.items():
        st = doc.styles[f"Heading {level}"]
        st.font.name = FONT
        st.font.size = Pt(12)
        st.font.bold = True
        st.font.italic = False
        st.font.color.rgb = RGBColor(0, 0, 0)
        srpr = st.element.get_or_add_rPr()
        sf = srpr.find(qn("w:rFonts"))
        if sf is None:
            sf = OxmlElement("w:rFonts")
            srpr.append(sf)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            sf.set(qn(attr), FONT)
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if sf.get(qn(attr)) is not None:
                del sf.attrib[qn(attr)]
        pf = st.paragraph_format
        pf.alignment = align
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.line_spacing = 1.5
        pf.first_line_indent = Cm(0)
        pf.keep_with_next = True
        pf.page_break_before = brk


def heading(doc, text, level, page_break=None):
    p = doc.add_paragraph(style=f"Heading {level}")
    set_font(p.add_run(text), size=12, bold=True)
    if page_break is not None:
        p.paragraph_format.page_break_before = page_break
    return p


# ---------------------------------------------------------------------------
# Numbering of tables, figures and code listings
# ---------------------------------------------------------------------------

def number_items():
    """Chapter-based numbers ("2.3") for every table/figure/code block, keyed by its key."""
    numbers, prefix, counters = {}, None, {}
    for block in BODY:
        kind = block[0]
        if kind == "h1":
            m = re.match(r"(\d)-БӨЛҮМ", block[1])
            prefix = m.group(1) if m else None
        elif kind == "h2" and re.match(r"[А-Я]-тиркеме", block[1]):
            prefix = block[1][0]
        elif kind in ("table", "fig", "code"):
            group = {"table": "tab", "fig": "fig", "code": "code"}[kind]
            n = counters.get((prefix, group), 0) + 1
            counters[(prefix, group)] = n
            label = f"{prefix}.{n}" if prefix else str(n)
            key = block[1] if kind == "table" else (block[3] if kind == "fig" and len(block) > 3 else
                                                    Path(block[1]).stem if kind == "fig" else block[1])
            numbers[(group, key)] = label
            numbers[id(block)] = label
    return numbers


def resolve(text, numbers):
    def sub(m):
        group, key = m.group(1), m.group(2)
        if (group, key) not in numbers:
            raise KeyError(f"unknown cross-reference {{{group}:{key}}}")
        return numbers[(group, key)]
    return re.sub(r"\{(tab|fig):(\w+)\}", sub, text)


# ---------------------------------------------------------------------------
# Blocks
# ---------------------------------------------------------------------------

def add_table(doc, key, label):
    title, header, rows, note = TABLES[key]
    p = para(doc, "", align="left", before=12, after=4, spacing=1.0, keep_next=True)
    set_font(p.add_run(f"{label}-таблица. "), bold=True)
    set_font(p.add_run(title))
    tc_entry(p, f"{label}-таблица. {title}", "T")
    size = 9 if len(header) >= 8 else 10
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_borders(table)
    widths = column_widths(header, rows)
    for col, width in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        col.set(qn("w:w"), str(int(width * 567)))   # twips
    left = [c == 0 or max(len(r[c]) for r in rows) > 25 for c in range(len(header))]
    for r, values in enumerate([header] + rows):
        row = table.rows[r]
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if r == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for c, value in enumerate(values):
            cell = row.cells[c]
            cell.width = Cm(widths[c])
            cell.text = ""
            cp = cell.paragraphs[0]
            set_font(cp.add_run(value), size=size, bold=(r == 0))
            fmt(cp, before=1, after=1, spacing=1.0, align="left" if left[c] else "center",
                keep_next=r < len(rows))
    if note:
        para(doc, note, size=10, align="left", before=3, spacing=1.0)
    para(doc, "", before=0, spacing=1.0)


def column_widths(header, rows, cm_per_char=0.25, pad=0.5):
    """Column widths (cm): every column gets room for its longest unbreakable token (a word, or a
    whole short cell such as "0.723 ± 0.006"); the rest of the text width goes to long columns."""
    mins, wants = [], []
    for c, head in enumerate(header):
        cells = [r[c] for r in rows] + [head]
        tokens = [w for cell in cells for w in cell.split()] + [cell for cell in cells if len(cell) <= 16]
        longest = max(len(t) for t in tokens)
        longest = max(longest, max(len(w) for w in head.split()) * 1.15)   # header is bold
        mins.append(longest * cm_per_char + pad)
        wants.append(min(max(len(cell) for cell in cells), 45) * cm_per_char + pad)
    spare = TEXT_WIDTH_CM - sum(mins)
    if spare <= 0:
        return [TEXT_WIDTH_CM * m / sum(mins) for m in mins]
    extra = [max(w - m, 0) for w, m in zip(wants, mins)]
    if sum(extra) == 0:
        extra = mins
    total = sum(extra)
    return [m + spare * e / total for m, e in zip(mins, extra)]


def find_figure(name):
    for d in FIG_DIRS:
        if (d / name).exists():
            return d / name
    raise FileNotFoundError(f"{name}: run generate_thesis_kg_figures.py / generate_final_report_figures.py")


def add_figure(doc, name, caption, label):
    p = para(doc, "", align="center", before=12, spacing=1.0, keep_next=True)
    p.add_run().add_picture(str(find_figure(name)), width=Cm(TEXT_WIDTH_CM))
    cp = para(doc, "", align="center", before=4, after=8, spacing=1.0)
    set_font(cp.add_run(f"{label}-сүрөт. "), bold=True)
    set_font(cp.add_run(caption))
    tc_entry(cp, f"{label}-сүрөт. {caption}", "F")


def add_equation(doc, formula, number):
    p = para(doc, "", align="left", before=6, after=6)
    stops = p.paragraph_format.tab_stops
    stops.add_tab_stop(Cm(TEXT_WIDTH_CM / 2), WD_TAB_ALIGNMENT.CENTER)
    stops.add_tab_stop(Cm(TEXT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT)
    set_font(p.add_run(f"\t{formula}\t({number})"))


def extract_code(path, names):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    found = {n.name: ast.get_source_segment(src, n) for n in tree.body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names}
    missing = [n for n in names if n not in found]
    if missing:
        raise KeyError(f"{path}: {missing} not found")
    return "\n\n".join(found[n] for n in names)


def add_code(doc, title, path, names, label):
    p = para(doc, "", align="left", before=12, after=4, spacing=1.0, keep_next=True)
    set_font(p.add_run(f"{label}-код бөлүгү. "), bold=True)
    set_font(p.add_run(title))
    tc_entry(p, f"{label}-код бөлүгү. {title}", "C")
    table = doc.add_table(rows=1, cols=1)
    set_cell_borders(table)
    cell = table.rows[0].cells[0]
    cell.text = ""
    first = True
    for line in extract_code(path, names).splitlines():
        cp = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        run = cp.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(8)
        rpr = run._r.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.append(rf)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(attr), "Courier New")
        fmt(cp, before=0, after=0, spacing=1.0, align="left")
    para(doc, "", before=0, spacing=1.0)


def add_references(doc):
    for ref in CH34.REFERENCES:
        p = para(doc, ref, align="left", before=6, spacing=1.0)
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)


def render_body(doc, numbers):
    for block in BODY:
        kind = block[0]
        if kind in ("h1", "h2", "h3"):
            heading(doc, block[1], int(kind[1]))
        elif kind == "p":
            para(doc, resolve(block[1], numbers), indent=1.25)
        elif kind == "li":
            for item in block[1]:
                para(doc, "– " + resolve(item, numbers), indent=1.25, before=3)
        elif kind == "ol":
            for i, item in enumerate(block[1], start=1):
                para(doc, f"{i}) " + resolve(item, numbers), indent=1.25, before=3)
        elif kind == "table":
            add_table(doc, block[1], numbers[id(block)])
        elif kind == "fig":
            add_figure(doc, block[1], block[2], numbers[id(block)])
        elif kind == "eq":
            add_equation(doc, block[1], block[2])
        elif kind == "code":
            add_code(doc, block[1], block[2], block[3], numbers[id(block)])
        elif kind == "refs":
            add_references(doc)
        else:
            raise ValueError(f"unknown block {kind}")


# ---------------------------------------------------------------------------
# Front matter
# ---------------------------------------------------------------------------

def cover(doc, inner):
    first = True
    for line in FR.INSTITUTION:
        para(doc, line, bold=True, align="center", before=0, spacing=1.15, page_break=inner and first)
        first = False
    para(doc, FR.TITLE_KG.upper(), bold=True, align="center", before=96 if not inner else 72, spacing=1.5)
    if inner:
        para(doc, FR.PREPARED_LABEL, bold=True, align="center", before=60, spacing=1.15)
        para(doc, FR.AUTHOR, bold=True, align="center", before=0, spacing=1.15)
        para(doc, FR.SUPERVISOR_LABEL, bold=True, align="center", before=48, spacing=1.15)
        para(doc, FR.SUPERVISOR, bold=True, align="center", before=0, spacing=1.15)
        para(doc, FR.DEGREE, bold=True, align="center", before=60, spacing=1.15)
        para(doc, FR.DATE_LINE, bold=True, align="center", before=120, spacing=1.15)
    else:
        para(doc, FR.AUTHOR, bold=True, align="center", before=84, spacing=1.15)
        para(doc, FR.DEGREE, bold=True, align="center", before=246, spacing=1.15)
        para(doc, FR.DATE_LINE, bold=True, align="center", before=24, spacing=1.15)


def approval_page(doc):
    d = FR.DECISION
    para(doc, d["heading"], bold=True, align="center", before=0, after=18, page_break=True)
    para(doc, d["body"], align="justify", before=0)
    para(doc, d["date"], align="right", before=24)
    para(doc, d["committee_label"], align="left", before=36)
    for role in d["committee"]:
        p = para(doc, "", align="left", before=2)
        p.paragraph_format.left_indent = Cm(0.25)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(13.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.SPACES)
        set_font(p.add_run(f"{role}\t.................."))
    para(doc, d["decision_label"], bold=True, align="left", before=30)
    para(doc, d["decision_body"], align="justify", before=6)
    para(doc, d["date"], align="right", before=24)
    para(doc, d["director"], align="right", before=30)


def declaration_page(doc):
    d = FR.DECLARATION
    para(doc, d["heading"], bold=True, align="center", before=0, after=12, page_break=True)
    for text in d["body"]:
        para(doc, text, align="justify", indent=1.25)
    para(doc, d["sign"][0], align="right", before=48)
    para(doc, d["sign"][1], align="right", before=0)


def preface_page(doc):
    d = FR.PREFACE
    heading(doc, d["heading"], 1)
    for text in d["body"]:
        para(doc, text, indent=1.25)
    para(doc, d["author"], align="right", before=24)
    para(doc, d["place_date"], align="right", before=6)


def abstract_pages(doc):
    for a in FR.ABSTRACTS:
        h = heading(doc, a["heading"], 1)
        h.paragraph_format.space_after = Pt(6)
        title = a["title"]
        if a["heading"] == "GENİŞ ÖZET":   # Turkish capitals keep the dot: i -> İ, ı -> I
            title = title.replace("i", "İ").replace("ı", "I")
        para(doc, title.upper(), bold=True, align="center", before=0, after=6)
        for text in a["body"]:
            para(doc, text, align="justify", before=6)
        p = para(doc, "", align="justify", before=6)
        set_font(p.add_run(a["kw_label"] + " "), bold=True)
        set_font(p.add_run(a["keywords"]))


def lists_pages(doc):
    heading(doc, "МАЗМУНУ", 1)
    add_field(para(doc, "", align="left", before=0), 'TOC \\o "1-3" \\h \\z \\u', "МАЗМУНУ")
    heading(doc, "ТАБЛИЦАЛАР", 1)
    add_field(para(doc, "", align="left", before=0), "TOC \\h \\z \\f T", "ТАБЛИЦАЛАР")
    heading(doc, "СҮРӨТТӨР", 1)
    add_field(para(doc, "", align="left", before=0), "TOC \\h \\z \\f F", "СҮРӨТТӨР")
    heading(doc, "КОД БӨЛҮГҮ", 1, page_break=False).paragraph_format.space_before = Pt(24)
    add_field(para(doc, "", align="left", before=0), "TOC \\h \\z \\f C", "КОД БӨЛҮГҮ")
    heading(doc, "КЫСКАРТУУЛАР", 1)
    for abbr, meaning in FR.ABBREVIATIONS:
        p = para(doc, "", align="left", before=0)
        p.paragraph_format.left_indent = Cm(3.0)
        p.paragraph_format.first_line_indent = Cm(-3.0)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(3.0))
        set_font(p.add_run(abbr), bold=True)
        set_font(p.add_run(f"\t– {meaning}"))


# ---------------------------------------------------------------------------
# Build and finish in Word
# ---------------------------------------------------------------------------

def build(out: Path) -> None:
    doc = Document()
    style_headings(doc)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.left_margin = Cm(4.0), Cm(3.5)
    sec.bottom_margin, sec.right_margin = Cm(3.0), Cm(2.5)

    cover(doc, inner=False)
    cover(doc, inner=True)

    body = doc.add_section(WD_SECTION.NEW_PAGE)
    body.footer.is_linked_to_previous = False
    add_page_number(body)
    approval_page(doc)
    declaration_page(doc)
    preface_page(doc)
    abstract_pages(doc)
    lists_pages(doc)
    render_body(doc, number_items())
    doc.save(str(out))
    print("wrote", out.name)


def finish_in_word(docx: Path) -> None:
    import win32com.client

    cm = 28.3465
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        d = word.Documents.Open(str(docx))
        for wd_style, bold, indent in ((-20, False, 0.0), (-21, True, 0.5), (-22, False, 1.0)):
            st = d.Styles(wd_style)
            st.Font.Name = FONT
            st.Font.Size = 12
            st.Font.Bold = bold
            st.ParagraphFormat.LeftIndent = indent * cm
            st.ParagraphFormat.FirstLineIndent = 0
            st.ParagraphFormat.SpaceBefore = 0
            st.ParagraphFormat.SpaceAfter = 0
            st.ParagraphFormat.LineSpacingRule = 1   # 1.5 lines
            st.ParagraphFormat.Alignment = 0
        for _ in range(2):
            d.Fields.Update()
            for i in range(1, d.TablesOfContents.Count + 1):
                d.TablesOfContents(i).Update()
        d.Save()
        pdf = docx.with_suffix(".pdf")
        d.ExportAsFixedFormat(OutputFileName=str(pdf), ExportFormat=17, OpenAfterExport=False,
                              OptimizeFor=0, CreateBookmarks=1, DocStructureTags=True)
        print(f"wrote {pdf.name} ({d.ComputeStatistics(2)} pages)")
        d.Close(SaveChanges=0)
    finally:
        word.Quit()


if __name__ == "__main__":
    import sys

    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else OUT
    build(target)
    finish_in_word(target)
