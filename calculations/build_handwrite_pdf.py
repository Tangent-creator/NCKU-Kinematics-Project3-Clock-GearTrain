import os
import subprocess
from build_pdf_and_zip import md_to_html, find_edge, BASE_DIR

md_path = os.path.join(BASE_DIR, "手算過程_手寫抄寫稿.md")
html_path = os.path.join(BASE_DIR, "calculations", "handwrite_render.html")
pdf_path = os.path.join(BASE_DIR, "手算過程_手寫抄寫稿.pdf")

with open(md_path, "r", encoding="utf-8") as f:
    body = md_to_html(f.read())

html = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"/><title>專題作業三：手算過程</title>
<style>
  @page {{ size: A4; margin: 16mm 15mm; }}
  body {{ font-family: "Times New Roman", "KaiTi", "DFKai-SB", serif; font-size: 11.5pt; line-height: 1.7; color: #111827; }}
  h1 {{ font-size: 17pt; color: #0f2c59; border-bottom: 2px solid #0f2c59; padding-bottom: 5px; margin-top: 0; }}
  h2 {{ font-size: 13.5pt; color: #1d4ed8; margin-top: 16px; border-left: 4px solid #1d4ed8; padding-left: 8px; page-break-after: avoid; }}
  h3 {{ font-size: 11.5pt; color: #0f172a; margin-top: 10px; }}
  p, li {{ margin: 4px 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 8px 0 12px 0; font-size: 10pt; page-break-inside: avoid; }}
  th, td {{ border: 1px solid #94a3b8; padding: 5px 7px; text-align: center; }}
  th {{ background: #eff6ff; color: #0f2c59; }}
  .math {{ font-family: "Cambria Math", "Times New Roman", "KaiTi", serif; font-size: 11.2pt; }}
  .frac {{ display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; margin: 0 2px; line-height: 1.1; font-size: 0.92em; }}
  .frac .num {{ border-bottom: 1px solid #111827; padding: 0 3px 1px 3px; }}
  .frac .den {{ padding: 1px 3px 0 3px; }}
  .sqrt-bar {{ border-top: 1px solid #111827; padding: 0 2px; }}
  .cases-wrap {{ display: inline-flex; align-items: center; text-align: left; }}
  .cases-brace {{ font-size: 3.6em; font-weight: 100; line-height: 0.9; margin-right: 6px; }}
  .cases-body {{ line-height: 1.55; }}
  .math-block {{ font-family: "Cambria Math", "Times New Roman", "KaiTi", serif; font-size: 11.5pt; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 5px; padding: 8px 12px; margin: 8px 0; text-align: center; page-break-inside: avoid; }}
  hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 12px 0; }}
</style></head><body>{body}</body></html>"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

subprocess.run([find_edge(), "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", html_path], check=True)
print(f"Saved PDF: {pdf_path} ({os.path.getsize(pdf_path)/1024:.1f} KB)")
