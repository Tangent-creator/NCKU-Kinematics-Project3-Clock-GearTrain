"""
將 專題作業三_書面報告_主題四同軸時鐘輪系.md 轉換為排版精美之原生 Word (.docx) 報告：
  專題作業三_書面報告_主題四同軸時鐘輪系.docx
  - 全文中文字型：KaiTi（標楷體），英數字型：Times New Roman
  - 數學公式：原生 Word OMML (<m:oMath> / <m:oMathPara>)，支援堆疊分數 (<m:f>)、根號 (<m:rad>)、上下標、聯立方程組等
並重新打包 主題四_同軸時鐘輪系.zip（嚴格排除 ~$ 暫存鎖定檔）。
"""

import os
import re
import zipfile
from lxml import etree
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.md")
DOCX_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.docx")
MP4_PATH = os.path.join(BASE_DIR, "Clock_GearTrain_Motion.mp4")
ZIP_PATH = os.path.join(BASE_DIR, "主題四_同軸時鐘輪系.zip")

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
NSMAP = {"m": M_NS, "w": W_NS}

LATEX_SYMBOLS = {
    r"\varphi": "φ",
    r"\phi": "ϕ",
    r"\alpha": "α",
    r"\beta": "β",
    r"\gamma": "γ",
    r"\theta": "θ",
    r"\omega": "ω",
    r"\pi": "π",
    r"\psi": "ψ",
    r"\Delta": "Δ",
    r"\delta": "δ",
    r"\sigma": "σ",
    r"\mu": "μ",
    r"\lambda": "λ",
    r"\eta": "η",
    r"\tau": "τ",
    r"\rho": "ρ",
    r"\Omega": "Ω",
    r"\times": "×",
    r"\cdot": "·",
    r"\pm": "±",
    r"\mp": "∓",
    r"\div": "÷",
    r"\le": "≤",
    r"\leq": "≤",
    r"\ge": "≥",
    r"\geq": "≥",
    r"\neq": "≠",
    r"\ne": "≠",
    r"\approx": "≈",
    r"\equiv": "≡",
    r"\sim": "∼",
    r"\implies": "⇒",
    r"\Rightarrow": "⇒",
    r"\rightarrow": "→",
    r"\to": "→",
    r"\leftarrow": "←",
    r"\leftrightarrow": "↔",
    r"\in": "∈",
    r"\notin": "∉",
    r"\subset": "⊂",
    r"\varnothing": "Ø",
    r"\emptyset": "∅",
    r"\infty": "∞",
    r"\circ": "°",
    r"\quad": "\u2003",
    r"\qquad": "\u2003\u2003",
    r"\,": "\u2009",
    r"\ ": " ",
    r"\;": " ",
    r"\:": " ",
    r"\%": "%",
    r"\_": "_",
    r"\{": "{",
    r"\}": "}",
}

LATEX_FUNCS = {
    r"\sin": "sin",
    r"\cos": "cos",
    r"\tan": "tan",
    r"\max": "max",
    r"\min": "min",
    r"\log": "log",
    r"\ln": "ln",
    r"\lim": "lim",
    r"\exp": "exp",
}

BLACKBOARD_MAP = {
    "Z": "ℤ",
    "R": "ℝ",
    "N": "ℕ",
    "Q": "ℚ",
    "C": "ℂ",
}


def m_el(tag, **attrib):
    el = etree.Element(f"{{{M_NS}}}{tag}")
    for k, v in attrib.items():
        el.set(f"{{{M_NS}}}{k}", v)
    return el


def w_el(tag, **attrib):
    el = etree.Element(f"{{{W_NS}}}{tag}")
    for k, v in attrib.items():
        el.set(f"{{{W_NS}}}{k}", v)
    return el


def make_math_run(text, normal=False, bold=False, size_pt=None, color_hex=None):
    """建立 <m:r>，強制設定 Cambria Math + KaiTi 字型"""
    r = m_el("r")
    if normal or bold:
        rPr_m = m_el("rPr")
        if normal:
            rPr_m.append(m_el("nor"))
        if bold:
            rPr_m.append(m_el("sty", val="b" if normal else "bi"))
        r.append(rPr_m)

    rPr_w = w_el("rPr")
    rFonts = w_el("rFonts")
    rFonts.set(f"{{{W_NS}}}ascii", "Cambria Math")
    rFonts.set(f"{{{W_NS}}}hAnsi", "Cambria Math")
    rFonts.set(f"{{{W_NS}}}cs", "Cambria Math")
    rFonts.set(f"{{{W_NS}}}eastAsia", "標楷體")
    rPr_w.append(rFonts)

    if bold:
        rPr_w.append(w_el("b"))
    if size_pt is not None:
        half_pts = str(int(round(size_pt * 2)))
        rPr_w.append(w_el("sz", val=half_pts))
        rPr_w.append(w_el("szCs", val=half_pts))
    if color_hex:
        rPr_w.append(w_el("color", val=color_hex))
    r.append(rPr_w)

    t = m_el("t")
    t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    r.append(t)
    return r


def _extract_braced(s, start_idx):
    """從 s[start_idx] == '{' 起讀取完整成對大括號內容，回傳 (content, next_idx)"""
    assert s[start_idx] == "{"
    depth = 0
    i = start_idx
    buf = []
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt in ("{", "}", "_", "%"):
                buf.append(nxt)
                i += 2
                continue
        if ch == "{":
            if depth > 0:
                buf.append(ch)
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return "".join(buf), i + 1
            buf.append(ch)
        else:
            buf.append(ch)
        i += 1
    return "".join(buf), i


def tokenize_latex(s):
    """將 LaTeX 數學式切分為 token 串列"""
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "\\":
            # 雙反斜線 \\
            if i + 1 < n and s[i + 1] == "\\":
                tokens.append(("ROWSEP", r"\\"))
                i += 2
                continue
            # 單字元轉義命令
            if i + 1 < n and not s[i + 1].isalpha():
                tokens.append(("CMD", "\\" + s[i + 1]))
                i += 2
                continue
            # 字母命令
            j = i + 1
            while j < n and s[j].isalpha():
                j += 1
            cmd = s[i:j]
            i = j

            if cmd == r"\begin":
                while i < n and s[i].isspace():
                    i += 1
                if i < n and s[i] == "{":
                    env, i = _extract_braced(s, i)
                    tokens.append(("BEGIN", env))
                continue
            if cmd == r"\end":
                while i < n and s[i].isspace():
                    i += 1
                if i < n and s[i] == "{":
                    env, i = _extract_braced(s, i)
                    tokens.append(("END", env))
                continue
            if cmd in (r"\text", r"\texttt", r"\mathrm"):
                while i < n and s[i].isspace():
                    i += 1
                if i < n and s[i] == "{":
                    raw, i = _extract_braced(s, i)
                    raw = raw.replace("--", "–")
                    tokens.append(("TEXT", raw))
                continue
            if cmd == r"\left":
                while i < n and s[i].isspace():
                    i += 1
                if i < n:
                    if s[i] == "\\" and i + 1 < n:
                        delim = s[i + 1]
                        i += 2
                    else:
                        delim = s[i]
                        i += 1
                    tokens.append(("LEFT", delim))
                continue
            if cmd == r"\right":
                while i < n and s[i].isspace():
                    i += 1
                if i < n:
                    if s[i] == "\\" and i + 1 < n:
                        delim = s[i + 1]
                        i += 2
                    else:
                        delim = s[i]
                        i += 1
                    tokens.append(("RIGHT", delim))
                continue

            tokens.append(("CMD", cmd))
            continue

        if ch == "{":
            tokens.append(("LBRACE", "{"))
            i += 1
        elif ch == "}":
            tokens.append(("RBRACE", "}"))
            i += 1
        elif ch == "_":
            tokens.append(("SUB", "_"))
            i += 1
        elif ch == "^":
            tokens.append(("SUP", "^"))
            i += 1
        elif ch.isdigit():
            j = i
            while j < n and (s[j].isdigit() or (s[j] == "." and j + 1 < n and s[j + 1].isdigit())):
                j += 1
            tokens.append(("NUM", s[i:j]))
            i = j
        else:
            tokens.append(("CHAR", ch))
            i += 1
    return tokens


class LatexToOMMLParser:
    def __init__(self, tokens, size_pt=None, bold=False, color_hex=None):
        self.tokens = tokens
        self.pos = 0
        self.size_pt = size_pt
        self.base_bold = bold
        self.color_hex = color_hex

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def _run(self, text, normal=False, bold=False):
        return make_math_run(
            text,
            normal=normal,
            bold=(bold or self.base_bold),
            size_pt=self.size_pt,
            color_hex=self.color_hex,
        )

    def _is_degree_sup(self):
        """檢查下一個 token 是否為 \\circ 或 {\\circ}"""
        tok = self.peek()
        if not tok:
            return False
        if tok == ("CMD", r"\circ"):
            return True
        if tok[0] == "LBRACE" and self.pos + 2 < len(self.tokens):
            if self.tokens[self.pos + 1] == ("CMD", r"\circ") and self.tokens[self.pos + 2][0] == "RBRACE":
                return True
        return False

    def _consume_degree_sup(self):
        tok = self.consume()
        if tok[0] == "LBRACE":
            self.consume()  # \circ
            self.consume()  # }

    def parse_expr(self, stop_kinds=None, bold=False):
        elems = []
        stop_kinds = stop_kinds or set()
        while self.pos < len(self.tokens):
            tok = self.peek()
            if tok[0] in stop_kinds:
                break
            base_elems = self.parse_atom(bold=bold)
            if not base_elems:
                continue

            sub_elems = None
            sup_elems = None
            trailing_deg = False

            while self.pos < len(self.tokens) and self.peek()[0] in ("SUB", "SUP"):
                kind = self.consume()[0]
                if kind == "SUP" and self._is_degree_sup():
                    self._consume_degree_sup()
                    trailing_deg = True
                elif kind == "SUB":
                    sub_elems = self.parse_group_or_atom(bold=bold)
                else:
                    sup_elems = self.parse_group_or_atom(bold=bold)

            if sub_elems is not None and sup_elems is not None:
                node = m_el("sSubSup")
                e_node = m_el("e")
                for x in base_elems:
                    e_node.append(x)
                sub_node = m_el("sub")
                for x in sub_elems:
                    sub_node.append(x)
                sup_node = m_el("sup")
                for x in sup_elems:
                    sup_node.append(x)
                node.append(e_node)
                node.append(sub_node)
                node.append(sup_node)
                elems.append(node)
            elif sub_elems is not None:
                node = m_el("sSub")
                e_node = m_el("e")
                for x in base_elems:
                    e_node.append(x)
                sub_node = m_el("sub")
                for x in sub_elems:
                    sub_node.append(x)
                node.append(e_node)
                node.append(sub_node)
                elems.append(node)
            elif sup_elems is not None:
                node = m_el("sSup")
                e_node = m_el("e")
                for x in base_elems:
                    e_node.append(x)
                sup_node = m_el("sup")
                for x in sup_elems:
                    sup_node.append(x)
                node.append(e_node)
                node.append(sup_node)
                elems.append(node)
            else:
                elems.extend(base_elems)

            if trailing_deg:
                elems.append(self._run("°", normal=True, bold=bold))
        return elems

    def parse_group_or_atom(self, bold=False):
        tok = self.peek()
        if not tok:
            return []
        if tok[0] == "LBRACE":
            self.consume()
            res = self.parse_expr(stop_kinds={"RBRACE"}, bold=bold)
            if self.peek() and self.peek()[0] == "RBRACE":
                self.consume()
            return res
        return self.parse_atom(bold=bold)

    def parse_atom(self, bold=False):
        tok = self.peek()
        if not tok:
            return []
        kind, val = self.consume()

        if kind == "LBRACE":
            res = self.parse_expr(stop_kinds={"RBRACE"}, bold=bold)
            if self.peek() and self.peek()[0] == "RBRACE":
                self.consume()
            return res

        if kind == "BEGIN" and val == "cases":
            rows = []
            while self.pos < len(self.tokens):
                if self.peek()[0] == "END":
                    self.consume()
                    break
                row_elems = self.parse_expr(stop_kinds={"ROWSEP", "END"}, bold=bold)
                if row_elems:
                    rows.append(row_elems)
                if self.peek() and self.peek()[0] == "ROWSEP":
                    self.consume()
            d_node = m_el("d")
            dPr = m_el("dPr")
            dPr.append(m_el("begChr", val="{"))
            dPr.append(m_el("endChr", val=""))
            d_node.append(dPr)
            d_e = m_el("e")
            eqArr = m_el("eqArr")
            eqArrPr = m_el("eqArrPr")
            eqArrPr.append(m_el("baseJc", val="center"))
            eqArr.append(eqArrPr)
            for row_elems in rows:
                row_e = m_el("e")
                for x in row_elems:
                    row_e.append(x)
                eqArr.append(row_e)
            d_e.append(eqArr)
            d_node.append(d_e)
            return [d_node]

        if kind == "LEFT":
            beg_chr = "" if val == "." else val
            inner = self.parse_expr(stop_kinds={"RIGHT"}, bold=bold)
            end_chr = ""
            if self.peek() and self.peek()[0] == "RIGHT":
                rv = self.consume()[1]
                end_chr = "" if rv == "." else rv
            d_node = m_el("d")
            dPr = m_el("dPr")
            dPr.append(m_el("begChr", val=beg_chr))
            dPr.append(m_el("endChr", val=end_chr))
            d_node.append(dPr)
            d_e = m_el("e")
            for x in inner:
                d_e.append(x)
            d_node.append(d_e)
            return [d_node]

        if kind == "CMD":
            if val == r"\frac":
                num_elems = self.parse_group_or_atom(bold=bold)
                den_elems = self.parse_group_or_atom(bold=bold)
                f_node = m_el("f")
                fPr = m_el("fPr")
                fPr.append(m_el("type", val="bar"))
                f_node.append(fPr)
                num_node = m_el("num")
                for x in num_elems:
                    num_node.append(x)
                den_node = m_el("den")
                for x in den_elems:
                    den_node.append(x)
                f_node.append(num_node)
                f_node.append(den_node)
                return [f_node]

            if val == r"\sqrt":
                deg_elems = None
                if self.peek() == ("CHAR", "["):
                    self.consume()
                    # parse until ]
                    deg_tokens = []
                    while self.pos < len(self.tokens) and self.peek() != ("CHAR", "]"):
                        deg_tokens.append(self.consume())
                    if self.peek() == ("CHAR", "]"):
                        self.consume()
                    deg_parser = LatexToOMMLParser(deg_tokens, self.size_pt, self.base_bold, self.color_hex)
                    deg_elems = deg_parser.parse_expr(bold=bold)
                arg_elems = self.parse_group_or_atom(bold=bold)
                rad = m_el("rad")
                radPr = m_el("radPr")
                if deg_elems is None:
                    radPr.append(m_el("degHide", val="1"))
                rad.append(radPr)
                deg = m_el("deg")
                if deg_elems:
                    for x in deg_elems:
                        deg.append(x)
                rad.append(deg)
                rad_e = m_el("e")
                for x in arg_elems:
                    rad_e.append(x)
                rad.append(rad_e)
                return [rad]

            if val == r"\mathbf":
                return self.parse_group_or_atom(bold=True)

            if val == r"\mathbb":
                # 讀取大括號或單字元並對應黑板粗體
                tok2 = self.peek()
                if tok2 and tok2[0] == "LBRACE":
                    self.consume()
                    chars = []
                    while self.pos < len(self.tokens) and self.peek()[0] != "RBRACE":
                        chars.append(self.consume()[1])
                    if self.peek() and self.peek()[0] == "RBRACE":
                        self.consume()
                    txt = "".join(BLACKBOARD_MAP.get(c, c) for c in chars)
                    return [self._run(txt, normal=True, bold=bold)]
                elif tok2:
                    c = self.consume()[1]
                    return [self._run(BLACKBOARD_MAP.get(c, c), normal=True, bold=bold)]
                return []

            if val in LATEX_FUNCS:
                return [self._run(LATEX_FUNCS[val], normal=True, bold=bold)]

            if val in LATEX_SYMBOLS:
                return [self._run(LATEX_SYMBOLS[val], normal=False, bold=bold)]

            return [self._run(val[1:], normal=True, bold=bold)]

        if kind == "TEXT":
            return [self._run(val, normal=True, bold=bold)]

        if kind == "NUM":
            return [self._run(val, normal=False, bold=bold)]

        if kind == "CHAR":
            ch = "−" if val == "-" else val
            return [self._run(ch, normal=False, bold=bold)]

        return []


def build_omath(latex_str, display=False, size_pt=None, bold=False, color_hex=None):
    """將 LaTeX 字串轉換為原生 Word OMML 元素 (<m:oMath> 或 <m:oMathPara>)"""
    tokens = tokenize_latex(latex_str.strip())
    parser = LatexToOMMLParser(tokens, size_pt=size_pt, bold=bold, color_hex=color_hex)
    elems = parser.parse_expr()

    if display:
        para = etree.Element(f"{{{M_NS}}}oMathPara", nsmap=NSMAP)
        paraPr = m_el("oMathParaPr")
        paraPr.append(m_el("jc", val="center"))
        para.append(paraPr)
        omath = m_el("oMath")
        for x in elems:
            omath.append(x)
        para.append(omath)
        return para
    else:
        omath = etree.Element(f"{{{M_NS}}}oMath", nsmap=NSMAP)
        for x in elems:
            omath.append(x)
        return omath


def apply_standard_fonts(rPr):
    """對任意 <w:rPr> 統一設定英數 Times New Roman、中文 KaiTi"""
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    rFonts.set(qn("w:eastAsia"), "標楷體")


def set_run_font(run, size_pt=10.5, bold=False, italic=False, color_rgb=None):
    run.font.name = "Times New Roman"
    rPr = run._element.get_or_add_rPr()
    apply_standard_fonts(rPr)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color_rgb:
        run.font.color.rgb = RGBColor(*color_rgb)


def rgb_to_hex(color_rgb):
    if not color_rgb:
        return None
    return f"{color_rgb[0]:02X}{color_rgb[1]:02X}{color_rgb[2]:02X}"


def add_formatted_runs(p, text, base_size=10.5, bold=False, italic=False, color_rgb=None):
    """解析行內 **粗體**, `code`, $math$, [link](...) 並寫入段落（數學式採原生 OMML）"""
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"`\1`", text)
    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\$[^$]+\$)")
    pos = 0
    color_hex = rgb_to_hex(color_rgb)

    for m in pattern.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_run_font(r, size_pt=base_size, bold=bold, italic=italic, color_rgb=color_rgb)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            add_formatted_runs(p, tok[2:-2], base_size=base_size, bold=True, italic=italic, color_rgb=color_rgb)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(
                r,
                size_pt=base_size - 0.5,
                bold=bold,
                italic=italic,
                color_rgb=color_rgb,
            )
        elif tok.startswith("$") and tok.endswith("$"):
            omath = build_omath(
                tok[1:-1],
                display=False,
                size_pt=base_size,
                bold=bold,
                color_hex=color_hex,
            )
            p._p.append(omath)
        pos = m.end()

    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, size_pt=base_size, bold=bold, italic=italic, color_rgb=color_rgb)


def split_md_table_row(line):
    """分割 Markdown 表格列，忽略行內數學 $...$ 與行內程式碼 `...` 中的 | 符號"""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    cells = []
    buf = []
    in_math = False
    in_code = False
    for ch in s:
        if ch == "`" and not in_math:
            in_code = not in_code
            buf.append(ch)
        elif ch == "$" and not in_code:
            in_math = not in_math
            buf.append(ch)
        elif ch == "|" and not in_math and not in_code:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)
    cell_mar = parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        '<w:top w:w="55" w:type="dxa"/>'
        '<w:bottom w:w="55" w:type="dxa"/>'
        '<w:left w:w="85" w:type="dxa"/>'
        '<w:right w:w="85" w:type="dxa"/>'
        '</w:tblCellMar>'
    )
    tblPr.append(cell_mar)


def _estimate_visual_width(text):
    """估算儲存格文字視覺寬度（CJK=2, ASCII=1），忽略 LaTeX 語法標籤"""
    s = re.sub(r"\\[a-zA-Z]+", "X", text)
    s = re.sub(r"[\$`*{}^_]", "", s)
    w = 0.0
    for ch in s:
        w += 1.9 if ord(ch) > 127 else 0.95
    return max(w, 4.0)


def apply_smart_table_layout(table, headers, rows_data, total_dxa=9740):
    """設定固定總寬、依內容比例分配欄寬、跨頁重複表頭、禁止單列跨頁斷裂"""
    tblPr = table._tbl.tblPr
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>')
    tblPr.append(tblW)
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblLayout)

    ncols = len(headers)
    col_weights = []
    for c in range(ncols):
        hw = _estimate_visual_width(headers[c])
        cell_ws = [_estimate_visual_width(r[c]) for r in rows_data if c < len(r)]
        # 用 85 百分位/最大值加權，避免超長說明把數值欄壓得太扁
        max_w = max([hw] + cell_ws) if cell_ws else hw
        avg_w = (sum(cell_ws) / len(cell_ws)) if cell_ws else hw
        score = max(hw * 1.05, 0.55 * max_w + 0.45 * avg_w)
        # 壓縮極長欄位（如長說明欄）的權重上限，讓公式欄與數值欄有足夠空間
        score = min(score, 42.0)
        col_weights.append(max(score, 7.0))

    total_w = sum(col_weights)
    col_dxas = [int(round(total_dxa * w / total_w)) for w in col_weights]
    # 補齊捨入誤差
    col_dxas[-1] += total_dxa - sum(col_dxas)

    tblGrid = table._tbl.tblGrid
    if tblGrid is not None:
        table._tbl.remove(tblGrid)
    new_grid = OxmlElement("w:tblGrid")
    for w_dxa in col_dxas:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w_dxa))
        new_grid.append(gc)
    table._tbl.insert(1, new_grid)

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for c_idx, cell in enumerate(row.cells):
            tcPr = cell._tc.get_or_add_tcPr()
            for old_w in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old_w)
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:w"), str(col_dxas[c_idx]))
            tcW.set(qn("w:type"), "dxa")
            tcPr.append(tcW)
            vAlign = OxmlElement("w:vAlign")
            vAlign.set(qn("w:val"), "center")
            tcPr.append(vAlign)


def add_cover_page(doc):
    """建立成大機械系專題報告封面（精確控制在第一頁內，不溢頁）"""
    def _add_center(text, size_pt, bold=False, space_before=0, space_after=6):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        set_run_font(r, size_pt=size_pt, bold=bold)
        return p

    _add_center("國 立 成 功 大 學", 22, bold=True, space_before=72, space_after=10)
    _add_center("機 械 工 程 學 系", 22, bold=True, space_before=4, space_after=24)
    _add_center("機動學（二）專題作業三", 18, bold=True, space_before=12, space_after=12)
    _add_center("齒輪輪系的設計、建模與運動模擬", 16, bold=True, space_before=4, space_after=48)
    _add_center("主題四：同軸時鐘輪系（精確 12 : 1）", 16, bold=True, space_before=10, space_after=96)

    _add_center("組員", 13.5, bold=True, space_before=12, space_after=10)
    for member in [
        "陳國靖（E14135031）",
        "戴子宇（E14135065）",
        "李恩祈（E14135332）",
        "洪慧倢（E14136370）",
    ]:
        _add_center(member, 13, bold=False, space_before=2, space_after=6)

    _add_center("2026 年 12 月 24 日", 13, bold=False, space_before=64, space_after=0)
    doc.add_page_break()


def configure_style_fonts(doc):
    for style_name in ("Normal", "List Bullet"):
        if style_name in doc.styles:
            st = doc.styles[style_name]
            st.font.name = "Times New Roman"
            rPr = st._element.get_or_add_rPr()
            apply_standard_fonts(rPr)
            if style_name == "Normal":
                st.font.size = Pt(10.5)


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

    # 預設樣式字型設定（英數 Times New Roman，中文標楷體）
    configure_style_fonts(doc)

    # 加入正式封面頁（第一頁）
    add_cover_page(doc)

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # 略過已在封面顯示之最頂層標題 (# 與 ## 主題四)
        if stripped.startswith("# ") or stripped.startswith("## 主題四"):
            i += 1
            continue

        # 區塊數學 $$...$$ -> 原生 OMML <m:oMathPara>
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
                math_body = "\n".join(buf)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            omath_para = build_omath(math_body, display=True, size_pt=10.5, color_hex="000000")
            p._p.append(omath_para)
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
                p_img.paragraph_format.keep_with_next = True
                r_img = p_img.add_run()
                set_run_font(r_img, size_pt=10.0)
                base_fn = os.path.basename(full).lower()
                if base_fn.startswith("hw_2_"):
                    img_w = Inches(5.8)
                elif base_fn.startswith("hw_"):
                    img_w = Inches(6.0)
                elif "fig2_" in base_fn:
                    img_w = Inches(4.0)
                elif "fig1_" in base_fn:
                    img_w = Inches(4.6)
                elif "fig3_" in base_fn or "fig4_" in base_fn:
                    img_w = Inches(5.6)
                else:
                    img_w = Inches(4.7)
                r_img.add_picture(full, width=img_w)

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_after = Pt(8)
                r = p_cap.add_run(alt)
                set_run_font(r, size_pt=9.5, bold=True)
            i += 1
            continue

        # 表格
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            headers = split_md_table_row(stripped)
            aligns_raw = split_md_table_row(lines[i + 1].strip())
            rows_data = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows_data.append(split_md_table_row(lines[i].strip()))
                i += 1

            tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl)
            apply_smart_table_layout(tbl, headers, rows_data)

            # Header row
            for col_idx, h in enumerate(headers):
                cell = tbl.rows[0].cells[col_idx]
                set_cell_shading(cell, "F5F5F5")
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                add_formatted_runs(p, h, base_size=9.5, bold=True)

            # Data rows
            for r_idx, rdata in enumerate(rows_data):
                row_cells = tbl.rows[r_idx + 1].cells
                for col_idx in range(min(len(headers), len(rdata))):
                    cell = row_cells[col_idx]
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
            title_txt = m_h.group(2)
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            if lvl == 1:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(8)
                add_formatted_runs(p, title_txt, base_size=16.0, bold=True)
            elif lvl == 2:
                p.paragraph_format.space_before = Pt(14)
                p.paragraph_format.space_after = Pt(6)
                add_formatted_runs(p, title_txt, base_size=14.0, bold=True)
            elif lvl == 3:
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(4)
                add_formatted_runs(p, title_txt, base_size=12.0, bold=True)
            else:
                p.paragraph_format.space_before = Pt(7)
                p.paragraph_format.space_after = Pt(3)
                add_formatted_runs(p, title_txt, base_size=10.5, bold=True)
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
            add_formatted_runs(p, re.sub(r"^[-*]\s+", "", stripped), base_size=10.5)
            i += 1
            continue

        # 有序清單
        if re.match(r"^\d+\.\s+", stripped):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            add_formatted_runs(p, stripped, base_size=10.5)
            i += 1
            continue

        # 整段斜體補充註記 *(...)*
        if stripped.startswith("*(") and stripped.endswith(")*"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            add_formatted_runs(p, stripped[1:-1], base_size=9.5, italic=True)
            i += 1
            continue

        # 一般段落
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        add_formatted_runs(p, stripped, base_size=10.5)
        i += 1

    doc.save(DOCX_PATH)
    print(f"已產出 Word 書面報告: {DOCX_PATH} ({os.path.getsize(DOCX_PATH)/1024/1024:.2f} MB)")


def rebuild_zip():
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(DOCX_PATH, os.path.basename(DOCX_PATH))
        if os.path.exists(MP4_PATH):
            zf.write(MP4_PATH, os.path.basename(MP4_PATH))

        parts_dir = os.path.join(BASE_DIR, "solidworks", "parts")
        for fn in sorted(os.listdir(parts_dir)):
            if fn.startswith("~$"):
                continue
            if fn.upper().endswith(".SLDPRT"):
                zf.write(os.path.join(parts_dir, fn), f"SolidWorks_PackAndGo/{fn}")

        asm_dir = os.path.join(BASE_DIR, "solidworks", "assembly")
        for fn in sorted(os.listdir(asm_dir)):
            if fn.startswith("~$"):
                continue
            if fn.upper().endswith(".SLDASM"):
                zf.write(os.path.join(asm_dir, fn), f"SolidWorks_PackAndGo/{fn}")

        eq_file = os.path.join(BASE_DIR, "solidworks", "equations_N18_planet2.txt")
        if os.path.exists(eq_file):
            zf.write(eq_file, "SolidWorks_PackAndGo/equations_N18_planet2.txt")

    print(f"已更新繳交壓縮檔: {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/1024/1024:.2f} MB)")


if __name__ == "__main__":
    build_docx()
    rebuild_zip()
