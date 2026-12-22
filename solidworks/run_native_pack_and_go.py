"""
呼叫 SolidWorks 原生 Pack and Go API (Extension.GetPackAndGo / SavePackAndGo)
將 Clock_GearTrain_Assembly.SLDASM 與所有參考零件平整化打包並改寫相對路徑至：
  solidworks/PackAndGo_Output/
並同步補入 Compare_B4_N18.SLDASM、Planet2_N18_TB.SLDPRT 與 equations_N18_planet2.txt，
最後重新產生無任何 ~$ 暫存檔之最終繳交壓縮檔 主題四_同軸時鐘輪系.zip。
"""

import os
import shutil
import zipfile
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "Clock_GearTrain_Assembly.SLDASM")
CMP_ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "Compare_B4_N18.SLDASM")
PACK_DIR = os.path.join(BASE_DIR, "solidworks", "PackAndGo_Output")

DOCX_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.docx")
PDF_PATH = os.path.join(BASE_DIR, "專題作業三_書面報告_主題四同軸時鐘輪系.pdf")
MP4_PATH = os.path.join(BASE_DIR, "Clock_GearTrain_Motion.mp4")
ZIP_PATH = os.path.join(BASE_DIR, "主題四_同軸時鐘輪系.zip")


def run_pack_and_go_for_doc(sw, asm_path, target_dir):
    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    # 若已開啟會直接取得該文件，否則開啟
    doc = sw.OpenDoc6(asm_path, 2, 0, "", errs, warns)
    if doc is None:
        raise RuntimeError(f"無法開啟組合件: {asm_path}")

    ext = doc.Extension
    pg = ext.GetPackAndGo()
    pg.IncludeDrawings = False
    pg.IncludeSimulationResults = True
    pg.IncludeToolboxComponents = True
    pg.FlattenToSingleFolder = True

    ok_set = pg.SetSaveToName(True, target_dir)
    statuses = ext.SavePackAndGo(pg)
    print(f"原生 Pack and Go [{os.path.basename(asm_path)}]: SetSaveToName={ok_set}, 檔案數={len(statuses) if statuses else 0}")


def main():
    os.makedirs(PACK_DIR, exist_ok=True)
    for fn in os.listdir(PACK_DIR):
        fp = os.path.join(PACK_DIR, fn)
        if os.path.isfile(fp):
            try:
                os.remove(fp)
            except Exception:
                pass

    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True

    # 1. 對主組合件與 B.4 比對組合件執行原生 Pack and Go
    run_pack_and_go_for_doc(sw, ASM_PATH, PACK_DIR)
    run_pack_and_go_for_doc(sw, CMP_ASM_PATH, PACK_DIR)

    # 2. 補入方程式檔
    eq_src = os.path.join(BASE_DIR, "solidworks", "equations_N18_planet2.txt")
    if os.path.exists(eq_src):
        shutil.copy2(eq_src, os.path.join(PACK_DIR, "equations_N18_planet2.txt"))

    # 3. 打包乾淨的最終繳交壓縮檔 (嚴格過濾任何 ~$ 暫存鎖定檔)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(DOCX_PATH, os.path.basename(DOCX_PATH))
        if os.path.exists(PDF_PATH):
            zf.write(PDF_PATH, os.path.basename(PDF_PATH))
        zf.write(MP4_PATH, os.path.basename(MP4_PATH))
        for fn in sorted(os.listdir(PACK_DIR)):
            if fn.startswith("~$"):
                continue
            full = os.path.join(PACK_DIR, fn)
            if os.path.isfile(full):
                zf.write(full, f"SolidWorks_PackAndGo/{fn}")

    print(f"\n已完成原生 Pack and Go 並重建壓縮檔: {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/1024/1024:.2f} MB)")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        for info in zf.infolist():
            print(f"  - {info.filename} ({info.file_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
