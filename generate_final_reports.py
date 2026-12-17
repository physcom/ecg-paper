"""Build the final (Güz 2026) thesis reports in Turkish and Kyrgyz.

For each language this writes, into this folder:
  ELAMAN NAZARKULOV - genis final rapor <TR|KG>.docx
      16-week extended report, laid out by the KTMU thesis writing guideline
      (A4; margins top 4, left 3.5, bottom 3, right 2.5 cm; Times New Roman 12;
      1.5 line spacing; 1.25 cm first-line indent; 6 pt before paragraphs;
      table titles above, figure captions below; page number bottom right).
  Elaman Nazarkulov - short final rapor değerlendirme formu <TR|KG>.docx
      the official KTMU interim-report form, filled into the latest template
      without changing its layout (the Kyrgyz version translates its fixed text).

Text lives in final_report_content_tr.py / final_report_content_kg.py; figures come from
generate_final_report_figures.py.

    python generate_final_report_figures.py
    python generate_final_reports.py      (also writes a PDF of each file through Word)
"""

from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import final_report_content_kg as KG
import final_report_content_tr as TR

HERE = Path(__file__).resolve().parent
FIG_DIR = HERE / "docs" / "figures"
FORM_TEMPLATE = HERE / "Elaman Nazarkulov - short ara rapor değerlendirme formu_2026.docx"
FONT = "Times New Roman"
ALIGN = {"left": WD_ALIGN_PARAGRAPH.LEFT, "right": WD_ALIGN_PARAGRAPH.RIGHT,
         "center": WD_ALIGN_PARAGRAPH.CENTER, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def set_font(run, size=12, bold=None, italic=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rpr = run._r.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)


def fmt(p, *, before=6, after=0, spacing=1.5, indent=None, align=None, keep_next=False):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if spacing == 1.0:
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if indent is not None:
        pf.first_line_indent = Cm(indent)
    if align is not None:
        p.alignment = ALIGN[align] if isinstance(align, str) else align
    pf.keep_with_next = keep_next
    return p


def add_text(container, text, *, size=12, bold=False, italic=False, **kw):
    p = container.add_paragraph()
    set_font(p.add_run(text), size=size, bold=bold, italic=italic)
    return fmt(p, **kw)


def set_cell_borders(table):
    tbl = table._tbl
    pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    pr.append(borders)


def add_table(container, c, key, n_tab, size):
    """Numbered table: title above (single spacing), header row bold."""
    title, header, rows = c.TABLES[key]
    add_text(container, f"{c.TAB} {n_tab}. {title}", size=size, before=12, after=3, spacing=1.0,
             align="left", keep_next=True)
    table = container.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_cell_borders(table)
    for r, values in enumerate([header] + rows):
        for col, value in enumerate(values):
            cell = table.rows[r].cells[col]
            cell.text = ""
            p = cell.paragraphs[0]
            set_font(p.add_run(value), size=size - 2, bold=(r == 0))
            fmt(p, before=0, spacing=1.0, align="left" if col == 0 else "center",
                keep_next=r < len(rows))  # keeps the whole table on one page
    if key == "g5":
        add_text(container, c.TABLE_NOTE_G5, size=size - 2, before=2, spacing=1.0, align="left")
    return table


def add_figure(container, c, key, n_fig, size, width_cm):
    fname, caption = c.FIGURES[key]
    path = FIG_DIR / fname
    if not path.exists():
        raise FileNotFoundError(f"{path} — run generate_final_report_figures.py first")
    p = container.add_paragraph()
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    fmt(p, before=12, spacing=1.0, align="center", keep_next=True)
    add_text(container, f"{c.FIG} {n_fig}. {caption}", size=size, before=3, after=6, spacing=1.0,
             align="center")


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)
    set_font(run, size=12)


# ---------------------------------------------------------------------------
# Extended 16-week report
# ---------------------------------------------------------------------------

def build_extended(c, out: Path) -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.left_margin = Cm(4.0), Cm(3.5)
    sec.bottom_margin, sec.right_margin = Cm(3.0), Cm(2.5)
    sec.start_type = WD_SECTION.NEW_PAGE
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(12)
    add_page_number(sec)

    e = c.EXT
    for line in e["header"]:
        add_text(doc, line, size=12, bold=True, before=0, spacing=1.5, align="center")
    add_text(doc, e["doc_title"], size=14, bold=True, before=24, after=24, spacing=1.5, align="center")
    for label, value in e["info"]:
        p = doc.add_paragraph()
        set_font(p.add_run(f"{label}: "), bold=True)
        set_font(p.add_run(value))
        fmt(p, before=6, align="justify")

    def heading(text, level=1):
        # main headings: capitals, centred, 24 pt after; week headings: 3 pt before, bold
        if level == 1:
            add_text(doc, text, bold=True, before=24, after=24, align="center", keep_next=True)
        else:
            add_text(doc, text, bold=True, before=12, after=0, align="left", keep_next=True)

    def body(text):
        add_text(doc, text, before=6, indent=1.25, align="justify")

    heading(e["intro_heading"])
    for para in e["intro"]:
        body(para)

    n_tab = n_fig = 0
    for n, week in enumerate(e["weeks"], start=1):
        heading(e["week_label"].format(n=n), level=2)
        for item in week:
            if isinstance(item, str):
                body(item)
            elif item[0] == "table":
                n_tab += 1
                add_table(doc, c, item[1], n_tab, size=12)
            else:
                n_fig += 1
                add_figure(doc, c, item[1], n_fig, size=10, width_cm=15.0)

    heading(e["summary_heading"])
    for para in e["summary"]:
        body(para)
    doc.save(out)
    print("wrote", out.name)


# ---------------------------------------------------------------------------
# Short evaluation form (official template)
# ---------------------------------------------------------------------------

def clear_cell(cell):
    for p in cell._tc.findall(qn("w:p")):
        cell._tc.remove(p)


def cell_text(cell, text, *, bold=False, italic=False, align="left", size=11):
    p = cell.add_paragraph()
    set_font(p.add_run(text), size=size, bold=bold, italic=italic)
    fmt(p, before=3, spacing=1.15, align=align)
    return p


def set_cell(cell, text, **kw):
    clear_cell(cell)
    cell_text(cell, text, **kw)


def header_cell(cell, title, prompt):
    clear_cell(cell)
    cell_text(cell, title, bold=True)
    cell_text(cell, prompt, italic=True, align="justify")


def replace_paragraph_text(p, new):
    runs = [r for r in p.runs if r.text.strip()]
    if not runs:
        return
    runs[0].text = new
    for r in p.runs:
        if r._r is not runs[0]._r:
            r.text = ""


def translate_cover(doc, f):
    for p in doc.paragraphs:
        text = p.text.strip()
        if text in f["cover_paragraphs"]:
            replace_paragraph_text(p, f["cover_paragraphs"][text])
        elif text == TR.TITLE:
            replace_paragraph_text(p, KG.TITLE)
        else:
            for run in p.runs:
                for old, new in f["signature_runs"].items():
                    if old in run.text:
                        run.text = run.text.replace(old, new)


def build_form(c, out: Path) -> None:
    shutil.copyfile(FORM_TEMPLATE, out)
    doc = Document(out)
    f = c.FORM
    t = doc.tables

    # cover page
    for p in doc.paragraphs:
        if p.text.strip() in ("BAHAR DÖNEMİ", "GÜZ DÖNEMİ"):
            replace_paragraph_text(p, f["semester_cover"])
    if f["translate_template"]:
        translate_cover(doc, f)

    # table 0: letter to the head of department
    cell = t[0].rows[0].cells[0]
    clear_cell(cell)
    for text, bold, align in f["letter"]:
        cell_text(cell, text, bold=bold, align=align)

    # table 1: student tracking grid (status row and advisor opinion are left for the advisor)
    if f["translate_template"]:
        for r, (label, value) in enumerate(f["student_rows"]):
            set_cell(t[1].rows[r].cells[0], label, bold=True)
            set_cell(t[1].rows[r].cells[1], value)
        set_cell(t[1].rows[4].cells[0], f["report_no_label"], bold=True)
        set_cell(t[1].rows[5].cells[0], f["status_labels"][0], align="center")
        set_cell(t[1].rows[5].cells[-1], f["status_labels"][1], align="center")
        cell = t[1].rows[6].cells[0]
        clear_cell(cell)
        cell_text(cell, f["advisor_opinion"], italic=True)
        for _ in range(5):
            cell_text(cell, "")

    # table 2: report period
    if f["translate_template"]:
        for r, label in enumerate(f["period_labels"]):
            set_cell(t[2].rows[r].cells[0], label, bold=True)
    for r, key in enumerate(("period", "due", "given")):
        set_cell(t[2].rows[r].cells[1], f[key])

    # table 3: abstract and keywords
    if f["translate_template"]:
        header_cell(t[3].rows[0].cells[0], *f["abstract_header"])
    cell = t[3].rows[1].cells[0]
    clear_cell(cell)
    cell_text(cell, f["abstract_heading"], bold=True, align="center")
    for para in f["abstract"]:
        cell_text(cell, para, align="justify")
    set_cell(t[3].rows[2].cells[0], f["keywords"], align="justify")

    # table 4: sections 2-7, header rows 0,2,...,10 and body rows 1,3,...,11
    if f["translate_template"]:
        for i, (title, prompt) in enumerate(f["section_headers"]):
            header_cell(t[4].rows[2 * i].cells[0], title, prompt)
    n_tab = n_fig = 0
    cell = t[4].rows[1].cells[0]
    clear_cell(cell)
    for title, paras, items in f["sec2"]:
        cell_text(cell, title, bold=True)
        for para in paras:
            cell_text(cell, para, align="justify")
        for kind, key in items:
            if kind == "table":
                n_tab += 1
                add_table(cell, c, key, n_tab, size=11)
            else:
                n_fig += 1
                add_figure(cell, c, key, n_fig, size=10, width_cm=15.0)
    for row, key in ((3, "sec3"), (5, "sec4"), (7, "sec5"), (9, "sec6"), (11, "sec7")):
        cell = t[4].rows[row].cells[0]
        clear_cell(cell)
        for para in f[key]:
            cell_text(cell, para, align="justify")

    # table 5: publications
    if f["translate_template"]:
        set_cell(t[5].rows[0].cells[0], f["pub_header"], bold=True)
    cell = t[5].rows[1].cells[0]
    clear_cell(cell)
    cell_text(cell, f["pub_question"], align="justify")
    cell_text(cell, f["pub_hint"])
    for label, entries in zip(f["pub_labels"], (f["pub_articles"], f["pub_papers"], f["pub_projects"])):
        cell_text(cell, label, bold=True)
        for entry in entries:
            cell_text(cell, entry, align="justify")

    # table 6: references (alphabetical, hanging indent 2 cm)
    if f["translate_template"]:
        cell = t[6].rows[0].cells[0]
        clear_cell(cell)
        p = cell.add_paragraph()
        set_font(p.add_run(f["ref_header"][0]), size=11, bold=True)
        set_font(p.add_run(f["ref_header"][1]), size=11)
    cell = t[6].rows[1].cells[0]
    clear_cell(cell)
    for ref in c.REFERENCES:
        p = cell_text(cell, ref, align="left")
        p.paragraph_format.left_indent = Cm(2.0)
        p.paragraph_format.first_line_indent = Cm(-2.0)

    doc.save(out)
    print("wrote", out.name)


def main() -> None:
    from generate_wos_papers import docx_to_pdf

    outputs = []
    for code, c in (("TR", TR), ("KG", KG)):
        ext = HERE / f"ELAMAN NAZARKULOV - genis final rapor {code}.docx"
        form = HERE / f"Elaman Nazarkulov - short final rapor değerlendirme formu {code}.docx"
        build_extended(c, ext)
        build_form(c, form)
        outputs += [ext, form]
    docx_to_pdf([(d, d.with_suffix(".pdf")) for d in outputs])


if __name__ == "__main__":
    main()
