"""
將 專題作業三_書面報告_主題四同軸時鐘輪系.md 轉換為排版精美之原生 Word (.docx) 報告：
  專題作業三_書面報告_主題四同軸時鐘輪系.docx
並重新打包 主題四_同軸時鐘輪系.zip（同時內含 .docx 與 .pdf 報告、MP4 動畫與全部 SolidWorks 檔案）。
"""

import os
import re
import zipfile
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.md")
DOCX_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.docx")
PDF_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.pdf")
MP4_PATH = os.path.join(BASE_DIR, "Clock_GearTrain_Motion.mp4")
ZIP_PATH = os.path.join(BASE_DIR, "主題四_同軸時鐘輪系.zip")


def clean_math(s):
    """將 LaTeX 語法轉為乾淨 Unicode 數學文字"""
    for _ in range(4):
        s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    for _ in range(3):
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", s)
    s = re.sub(r"\\mathbf\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"\\text\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"\\mathbb\{Z\}", "ℤ", s)
    if r"\begin{cases}" in s:
        s = s.replace(r"\begin{cases}", "").replace(r"\end{cases}", "")
        s = s.replace(r"\\", "\n")
    reps = [
        (r"\left(", "("), (r"\right)", ")"),
        (r"\left[", "["), (r"\right]", "]"),
        (r"\times", "×"), (r"\cdot", "·"), (r"\pm", "±"),
        (r"\le", "≤"), (r"\ge", "≥"), (r"\approx", "≈"), (r"\implies", "⇒"),
        (r"\rightarrow", "→"), (r"\to", "→"), (r"\in", "∈"),
        (r"\varphi", "φ"), (r"\alpha", "α"), (r"\beta", "β"),
        (r"\theta", "θ"), (r"\omega", "ω"), (r"\pi", "π"), (r"\psi", "ψ"),
        (r"\Delta", "Δ"), (r"\varnothing", "Ø"), (r"^\circ", "°"),
        (r"\sin", "sin"), (r"\cos", "cos"), (r"\tan", "tan"),
        (r"\quad", "  "), (r"\qquad", "    "),
        (r"\,", " "), (r"\ ", " "), (r"\_", "_"),
    ]
    for a, b in reps:
        s = s.replace(a, b)
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"^\1", s)
    return s.strip()


def set_run_font(run, font_name="Microsoft JhengHei", size_pt=10.5, bold=False, italic=False, color_rgb=None):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color_rgb:
        run.font.color.rgb = RGBColor(*color_rgb)


def add_formatted_runs(p, text, base_size=10.5):
    """解析行內 **粗體**, `code`, $math$, [link](...) 並寫入段落"""
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"`\1`", text)
    # 依序切分 token: **...**, `...`, $...$
    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\$[^$]+\$)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_run_font(r, size_pt=base_size)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            inner = re.sub(r"\$([^$]+)\$", lambda mm: clean_math(mm.group(1)), tok[2:-2])
            r = p.add_run(inner)
            set_run_font(r, size_pt=base_size, bold=True)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, font_name="Consolas", size_pt=base_size - 0.8, color_rgb=(30, 64, 120))
        elif tok.startswith("$") and tok.endswith("$"):
            r = p.add_run(clean_math(tok[1:-1]))
            set_run_font(r, font_name="Cambria Math", size_pt=base_size)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, size_pt=base_size)


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def build_docx():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()

    # 頁面邊界設定 (A4)
    for sec in doc.sections:
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.75)
        sec.right_margin = Inches(0.75)

    # 預設 Normal 樣式字型
    normal = doc.styles["Normal"]
    normal.font.name = "Microsoft JhengHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")
    normal.font.size = Pt(10.5)

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # 區塊數學 $$...$$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                math_body = stripped[2:-2]
            else:
                buf = [stripped[2:]]
                i += 1
                while i < len(lines) and not lines[i].strip().endswith("$$"):
                    buf.append(lines[i])
                    i += 1
                if i < len(lines):
                    buf.append(lines[i].strip()[:-2])
                math_body = " ".join(buf)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(clean_math(math_body))
            set_run_font(r, font_name="Cambria Math", size_pt=10.8, color_rgb=(15, 44, 89))
            i += 1
            continue

        # 圖片 ![alt](path)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            alt, rel = m_img.group(1), m_img.group(2)
            full = os.path.join(BASE_DIR, rel.replace("/", os.sep))
            if os.path.exists(full):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(2)
                p_img.add_run().add_picture(full, width=Inches(5.8))

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_after = Pt(8)
                r = p_cap.add_run(alt)
                set_run_font(r, size_pt=9.0, bold=True, color_rgb=(71, 85, 105))
            i += 1
            continue

        # 表格
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            aligns_raw = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            rows_data = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows_data.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1

            tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl)

            # Header row
            for col_idx, h in enumerate(headers):
                cell = tbl.rows[0].cells[col_idx]
                set_cell_shading(cell, "E0ECFF")
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                add_formatted_runs(p, f"**{h}**", base_size=9.2)

            # Data rows
            for r_idx, rdata in enumerate(rows_data):
                row_cells = tbl.rows[r_idx + 1].cells
                for col_idx in range(min(len(headers), len(rdata))):
                    cell = row_cells[col_idx]
                    if r_idx % 2 == 1:
                        set_cell_shading(cell, "F8FAFC")
                    p = cell.paragraphs[0]
                    al = aligns_raw[col_idx] if col_idx < len(aligns_raw) else ""
                    if al.startswith(":") and al.endswith(":"):
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    elif al.endswith(":"):
                        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                    else:
                        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    add_formatted_runs(p, rdata[col_idx], base_size=9.0)

            p_sp = doc.add_paragraph()
            p_sp.paragraph_format.space_after = Pt(4)
            continue

        # 標題
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            lvl = len(m_h.group(1))
            title_txt = clean_math(m_h.group(2))
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            if lvl == 1:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(8)
                r = p.add_run(title_txt)
                set_run_font(r, size_pt=17.0, bold=True, color_rgb=(15, 44, 89))
            elif lvl == 2:
                p.paragraph_format.space_before = Pt(14)
                p.paragraph_format.space_after = Pt(6)
                r = p.add_run(title_txt)
                set_run_font(r, size_pt=13.5, bold=True, color_rgb=(29, 78, 216))
            elif lvl == 3:
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(4)
                r = p.add_run(title_txt)
                set_run_font(r, size_pt=11.5, bold=True, color_rgb=(15, 23, 42))
            else:
                p.paragraph_format.space_before = Pt(7)
                p.paragraph_format.space_after = Pt(3)
                r = p.add_run(title_txt)
                set_run_font(r, size_pt=10.5, bold=True, color_rgb=(51, 65, 85))
            i += 1
            continue

        # 引用
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(4)
            add_formatted_runs(p, stripped[1:].strip(), base_size=9.5)
            i += 1
            continue

        # 無序清單
        if re.match(r"^[-*]\s+", stripped):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            add_formatted_runs(p, re.sub(r"^[-*]\s+", "", stripped), base_size=10.0)
            i += 1
            continue

        # 有序清單
        if re.match(r"^\d+\.\s+", stripped):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            add_formatted_runs(p, stripped, base_size=10.0)
            i += 1
            continue

        # 一般段落
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        add_formatted_runs(p, stripped, base_size=10.0)
        i += 1

    doc.save(DOCX_PATH)
    print(f"已產出 Word 書面報告: {DOCX_PATH} ({os.path.getsize(DOCX_PATH)/1024/1024:.2f} MB)")


def rebuild_zip():
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(DOCX_PATH, os.path.basename(DOCX_PATH))
        if os.path.exists(PDF_PATH):
            zf.write(PDF_PATH, os.path.basename(PDF_PATH))
        zf.write(MP4_PATH, os.path.basename(MP4_PATH))
        parts_dir = os.path.join(BASE_DIR, "solidworks", "parts")
        for fn in sorted(os.listdir(parts_dir)):
            if fn.upper().endswith(".SLDPRT"):
                zf.write(os.path.join(parts_dir, fn), f"SolidWorks_PackAndGo/{fn}")
        asm_dir = os.path.join(BASE_DIR, "solidworks", "assembly")
        for fn in sorted(os.listdir(asm_dir)):
            if fn.upper().endswith(".SLDASM"):
                zf.write(os.path.join(asm_dir, fn), f"SolidWorks_PackAndGo/{fn}")
        eq_file = os.path.join(BASE_DIR, "solidworks", "equations_N18_planet2.txt")
        if os.path.exists(eq_file):
            zf.write(eq_file, "SolidWorks_PackAndGo/equations_N18_planet2.txt")

    print(f"已更新繳交壓縮檔: {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/1024/1024:.2f} MB)")


if __name__ == "__main__":
    build_docx()
    rebuild_zip()
