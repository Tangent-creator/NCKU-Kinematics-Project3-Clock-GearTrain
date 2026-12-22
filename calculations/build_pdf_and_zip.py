"""
1. 將 專題作業三_書面報告_主題四同軸時鐘輪系.md 轉換為排版精美之獨立 HTML（內嵌所有實機截圖與圖表）
2. 呼叫本機 Microsoft Edge Headless 匯出正式書面報告 PDF：
     專題作業三_書面報告_主題四同軸時鐘輪系.pdf
3. 打包期末繳交壓縮檔：
     主題四_同軸時鐘輪系.zip
   內含：書面報告 PDF、Clock_GearTrain_Motion.mp4、以及全部 SolidWorks 零件與組合件檔案。
"""

import os
import re
import base64
import shutil
import zipfile
import subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.md")
HTML_PATH = os.path.join(BASE_DIR, "calculations", "report_render.html")
PDF_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.pdf")
MP4_PATH = os.path.join(BASE_DIR, "Clock_GearTrain_Motion.mp4")
ZIP_PATH = os.path.join(BASE_DIR, "主題四_同軸時鐘輪系.zip")


def latex_to_html_math(s):
    """將 LaTeX 語法轉為真分式 (stacked fraction) 與乾淨 HTML/Unicode 數學排版"""
    # 處理 \frac{a}{b} -> 真上下分式
    for _ in range(5):
        s = re.sub(
            r"\\frac\{([^{}]+)\}\{([^{}]+)\}",
            r'<span class="frac"><span class="num">\1</span><span class="den">\2</span></span>',
            s,
        )
    # 處理 \sqrt{...}
    for _ in range(3):
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r'√<span class="sqrt-bar">\1</span>', s)
    # 處理 \mathbf{...}, \text{...}, \texttt{...}
    s = re.sub(r"\\mathbf\{([^{}]+)\}", r"<b>\1</b>", s)
    s = re.sub(r"\\text\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^{}]+)\}", r"<code>\1</code>", s)
    s = re.sub(r"\\mathbb\{Z\}", "ℤ", s)
    # 處理 \begin{cases}...\end{cases}
    if r"\begin{cases}" in s:
        inner = s.replace(r"\begin{cases}", "").replace(r"\end{cases}", "")
        rows = [r.strip() for r in inner.split(r"\\") if r.strip()]
        s = '<span class="cases-wrap"><span class="cases-brace">{</span><span class="cases-body">' + "<br>".join(rows) + "</span></span>"
    # 符號替換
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
        (r"\quad", "&nbsp;&nbsp;"), (r"\qquad", "&nbsp;&nbsp;&nbsp;&nbsp;"),
        (r"\,", " "), (r"\ ", " "), (r"\_", "_"),
    ]
    for a, b in reps:
        s = s.replace(a, b)
    # 上下標 _{...} / ^{...}
    s = re.sub(r"_\{([^{}]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9]+)", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([0-9*]+)", r"<sup>\1</sup>", s)
    return s


def inline_format(text):
    # 保護圖片 ![alt](path)
    def repl_img(m):
        alt, rel = m.group(1), m.group(2)
        full = os.path.join(BASE_DIR, rel.replace("/", os.sep))
        if os.path.exists(full):
            with open(full, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            return f'<figure><img src="data:image/png;base64,{b64}" alt="{alt}"/><figcaption>{alt}</figcaption></figure>'
        return f"<p>[圖片遺失: {rel}]</p>"

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)
    # 連結 [label](path)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"<code>\1</code>", text)
    # 行內數學 $...$
    text = re.sub(r"\$([^$]+)\$", lambda m: f'<span class="math">{latex_to_html_math(m.group(1))}</span>', text)
    # 粗體 / 斜體 / 行內程式碼
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


def md_to_html(md_text):
    lines = md_text.splitlines()
    out = []
    i = 0
    in_ul = False
    in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # 區塊數學 $$...$$
        if stripped.startswith("$$"):
            close_lists()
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
            out.append(f'<div class="math-block">{latex_to_html_math(math_body)}</div>')
            i += 1
            continue

        # 表格
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            aligns_raw = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for a in aligns_raw:
                if a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                elif a.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            out.append("<table><thead><tr>")
            for idx, h in enumerate(headers):
                al = aligns[idx] if idx < len(aligns) else "left"
                out.append(f'<th style="text-align:{al}">{inline_format(h)}</th>')
            out.append("</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>")
                for idx, c in enumerate(cells):
                    al = aligns[idx] if idx < len(aligns) else "left"
                    out.append(f'<td style="text-align:{al}">{inline_format(c)}</td>')
                out.append("</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        # 標題
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            close_lists()
            lvl = len(m_h.group(1))
            cls = ' class="part-title"' if lvl == 2 and m_h.group(2).startswith("Part ") else ""
            out.append(f"<h{lvl}{cls}>{inline_format(m_h.group(2))}</h{lvl}>")
            i += 1
            continue

        # 分隔線
        if stripped == "---":
            close_lists()
            out.append("<hr/>")
            i += 1
            continue

        # 引用區塊
        if stripped.startswith(">"):
            close_lists()
            out.append(f"<blockquote>{inline_format(stripped[1:].strip())}</blockquote>")
            i += 1
            continue

        # 無序清單
        if re.match(r"^[-*]\s+", stripped):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_format(re.sub(r'^[-*]\s+', '', stripped))}</li>")
            i += 1
            continue

        # 有序清單
        if re.match(r"^\d+\.\s+", stripped):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_format(re.sub(r'^\d+\.\s+', '', stripped))}</li>")
            i += 1
            continue

        # 空行
        if not stripped:
            close_lists()
            i += 1
            continue

        # 一般段落 / 獨立圖片
        close_lists()
        html_line = inline_format(stripped)
        if html_line.startswith("<figure>"):
            out.append(html_line)
        else:
            out.append(f"<p>{html_line}</p>")
        i += 1

    close_lists()
    return "\n".join(out)


def find_edge():
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError("找不到 Microsoft Edge 或 Chrome 瀏覽器以匯出 PDF")


def build_pdf():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md = f.read()

    body = md_to_html(md)
    html = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8"/>
<title>機動學(二)專題作業三：同軸時鐘輪系</title>
<style>
  @page {{ size: A4; margin: 16mm 15mm 16mm 15mm; }}
  body {{
    font-family: "Times New Roman", "KaiTi", "DFKai-SB", serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #1f2937;
    max-width: 100%;
  }}
  h1 {{ font-size: 18pt; color: #0f2c59; border-bottom: 2.5px solid #0f2c59; padding-bottom: 6px; margin-top: 0; }}
  h2 {{ font-size: 14pt; color: #1d4ed8; margin-top: 18px; border-left: 4px solid #1d4ed8; padding-left: 8px; page-break-after: avoid; }}
  h2.part-title {{ page-break-before: auto; margin-top: 22px; }}
  h3 {{ font-size: 12pt; color: #0f172a; margin-top: 14px; page-break-after: avoid; }}
  h4 {{ font-size: 11pt; color: #334155; margin-top: 10px; }}
  p, li {{ margin: 4px 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0 14px 0; font-size: 9.5pt; page-break-inside: avoid; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 7px; }}
  th {{ background: #eff6ff; color: #0f2c59; font-weight: bold; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  blockquote {{ background: #f1f5f9; border-left: 3.5px solid #64748b; margin: 8px 0; padding: 6px 10px; font-size: 9.8pt; color: #334155; }}
  code {{ font-family: "Times New Roman", Consolas, monospace; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-size: 9.5pt; }}
  .math {{ font-family: "Cambria Math", "Times New Roman", "KaiTi", serif; font-size: 10.8pt; }}
  .frac {{ display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; margin: 0 2px; line-height: 1.1; font-size: 0.92em; }}
  .frac .num {{ border-bottom: 1px solid #1f2937; padding: 0 3px 1px 3px; }}
  .frac .den {{ padding: 1px 3px 0 3px; }}
  .sqrt-bar {{ border-top: 1px solid #1f2937; padding: 0 2px; }}
  .cases-wrap {{ display: inline-flex; align-items: center; text-align: left; }}
  .cases-brace {{ font-size: 3.6em; font-weight: 100; line-height: 0.9; margin-right: 6px; }}
  .cases-body {{ line-height: 1.5; }}
  .math-block {{
    font-family: "Cambria Math", "Times New Roman", "KaiTi", serif;
    font-size: 11pt;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 5px;
    padding: 8px 14px;
    margin: 8px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  figure {{ text-align: center; margin: 10px 0 14px 0; page-break-inside: avoid; }}
  figure img {{ max-width: 92%; max-height: 290px; object-fit: contain; border: 1px solid #cbd5e1; border-radius: 4px; }}
  figcaption {{ font-size: 9pt; color: #475569; margin-top: 4px; font-weight: bold; }}
  hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 14px 0; }}
</style>
</head>
<body>
{body}
</body>
</html>"""

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    edge = find_edge()
    cmd = [
        edge,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH,
    ]
    print(f"正在使用 Edge Headless 匯出 PDF: {PDF_PATH}")
    subprocess.run(cmd, check=True)
    print(f"PDF 產出成功！大小: {os.path.getsize(PDF_PATH)/1024/1024:.2f} MB")


def build_zip():
    print(f"\n正在打包繳交壓縮檔: {ZIP_PATH}")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        # 1. 書面報告 PDF 與 DOCX
        zf.write(PDF_PATH, os.path.basename(PDF_PATH))
        docx_path = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.docx")
        if os.path.exists(docx_path):
            zf.write(docx_path, os.path.basename(docx_path))
        # 2. 運動動畫 MP4
        zf.write(MP4_PATH, os.path.basename(MP4_PATH))
        # 3. SolidWorks 檔案 (嚴格過濾 ~$ 暫存鎖定檔)
        parts_dir = os.path.join(BASE_DIR, "solidworks", "parts")
        for fn in sorted(os.listdir(parts_dir)):
            if fn.upper().endswith(".SLDPRT") and not fn.startswith("~$"):
                zf.write(os.path.join(parts_dir, fn), f"SolidWorks_PackAndGo/{fn}")
        asm_dir = os.path.join(BASE_DIR, "solidworks", "assembly")
        for fn in sorted(os.listdir(asm_dir)):
            if fn.upper().endswith(".SLDASM") and not fn.startswith("~$"):
                zf.write(os.path.join(asm_dir, fn), f"SolidWorks_PackAndGo/{fn}")
        eq_file = os.path.join(BASE_DIR, "solidworks", "equations_N18_planet2.txt")
        if os.path.exists(eq_file):
            zf.write(eq_file, "SolidWorks_PackAndGo/equations_N18_planet2.txt")

    print(f"壓縮檔打包完成！大小: {os.path.getsize(ZIP_PATH)/1024/1024:.2f} MB")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        print("壓縮檔內含項目：")
        for info in zf.infolist():
            print(f"  - {info.filename} ({info.file_size/1024:.1f} KB)")


if __name__ == "__main__":
    build_pdf()
    build_zip()
