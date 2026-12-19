"""
從本機 SolidWorks Toolbox 公制範本 (Ansi Metric) 產生本專題所需之標準齒輪零件：
  1. Planet2_N18_TB.SLDPRT       (m=0.5, N=18, phi=20°, b=4mm, 孔 Ø3mm) -> Part B.4 疊合比對用
  2. Sun1_Planet1_N24_TB.SLDPRT  (m=0.5, N=24, phi=20°, b=4mm, 孔 Ø4mm) -> 第一級太陽輪 & 行星輪
  3. Sun2_N36_TB.SLDPRT          (m=0.5, N=36, phi=20°, b=4mm, 孔 Ø6mm) -> 第二級太陽輪
  4. Ring_N72_TB.SLDPRT          (m=0.5, N=72, phi=20°, b=12mm, 外徑 Ø44mm) -> 共用固定內齒環
並建立 Part B.4 疊合比對組合件 (Compare_B4_N18.SLDASM) 與輸出 SolidWorks 實機截圖。
"""

import os
import math
import shutil
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS_DIR = os.path.join(BASE_DIR, "solidworks", "parts")
ASM_DIR = os.path.join(BASE_DIR, "solidworks", "assembly")
FIG_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(PARTS_DIR, exist_ok=True)
os.makedirs(ASM_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

TB_SPUR = r"C:\SOLIDWORKS Data\browser\Ansi Metric\power transmission\gears\spur gear_am.sldprt"
TB_INTERNAL = r"C:\SOLIDWORKS Data\browser\Ansi Metric\power transmission\gears\internal spur gear_am.sldprt"

MM = 0.001
DEG = math.pi / 180.0
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def set_dim(doc, dim_name, val):
    p = doc.Parameter(dim_name)
    if p is None:
        print(f"  [WARN] 找不到尺寸: {dim_name}")
        return False
    p.SystemValue = val
    return True


def suppress_feature_if_exists(doc, feat_names):
    for name in feat_names:
        if doc.Extension.SelectByID2(name, "BODYFEATURE", 0.0, 0.0, 0.0, False, 0, NULL_DISPATCH, 0):
            _ = doc.EditSuppress2


def make_tb_spur_gear(sw, out_name, N, width_mm, bore_mm, backlash_mm=0.02):
    dst = os.path.join(PARTS_DIR, out_name)
    shutil.copy2(TB_SPUR, dst)
    os.chmod(dst, 0o666)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    doc = sw.OpenDoc6(dst, 1, 0, "", errs, warns)

    # 隱藏多餘的 Hub 與鍵槽特徵 (若存在)
    suppress_feature_if_exists(doc, ["HubNearOne", "HubNearBoth", "HubFar", "Keyway"])

    # 設定 HoldingSke 參數 (注意: Num_teeth, Show_teeth, Ap 在 Toolbox 裡為角度單位 rad = value * pi/180)
    set_dim(doc, "Module@HoldingSke", 0.5 * MM)
    set_dim(doc, "Num_teeth@HoldingSke", N * DEG)
    set_dim(doc, "Show_teeth@HoldingSke", N * DEG)
    set_dim(doc, "Ap@HoldingSke", 20.0 * DEG)
    set_dim(doc, "Width@HoldingSke", width_mm * MM)
    set_dim(doc, "Overall_len@HoldingSke", width_mm * MM)
    set_dim(doc, "Bore@HoldingSke", bore_mm * MM)
    set_dim(doc, "Backlash@HoldingSke", backlash_mm * MM)  # 微小標準背隙避免圓弧近似重疊

    doc.ForceRebuild3(False)
    doc.ViewZoomtofit2()
    ok = doc.Save3(1, errs, warns)
    print(f"已產生 Toolbox 正齒輪: {out_name} (N={N}, b={width_mm}mm, bore={bore_mm}mm, save={ok}, err={errs.value})")
    sw.CloseDoc(doc.GetTitle)
    return dst


def make_tb_internal_gear(sw, out_name, N, width_mm, od_mm):
    dst = os.path.join(PARTS_DIR, out_name)
    shutil.copy2(TB_INTERNAL, dst)
    os.chmod(dst, 0o666)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    doc = sw.OpenDoc6(dst, 1, 0, "", errs, warns)

    set_dim(doc, "Module@HoldingSke", 0.5 * MM)
    set_dim(doc, "Num_teeth@HoldingSke", N * DEG)
    set_dim(doc, "Show_teeth@HoldingSke", N * DEG)
    set_dim(doc, "Ap@HoldingSke", 20.0 * DEG)
    set_dim(doc, "Width@HoldingSke", width_mm * MM)
    set_dim(doc, "Diameter@HoldingSke", od_mm * MM)
    set_dim(doc, "Backlash@HoldingSke", 0.02 * MM)

    doc.ForceRebuild3(False)
    doc.ViewZoomtofit2()
    ok = doc.Save3(1, errs, warns)
    print(f"已產生 Toolbox 內齒輪: {out_name} (N={N}, b={width_mm}mm, OD={od_mm}mm, save={ok}, err={errs.value})")
    sw.CloseDoc(doc.GetTitle)
    return dst


def build_b4_comparison(sw, inv_path, tb_path):
    """建立 Part B.4 疊合比對組合件並輸出截圖"""
    # swDefaultTemplateAssembly = 9
    asm_tpl = sw.GetUserPreferenceStringValue(9)
    asm = sw.NewDocument(asm_tpl, 0, 0, 0)
    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)

    # 先開啟兩個零件讓 AddComponent5 能快速載入
    d1 = sw.OpenDoc6(inv_path, 1, 1, "", errs, warns)
    d2 = sw.OpenDoc6(tb_path, 1, 1, "", errs, warns)
    sw.ActivateDoc3(asm.GetTitle, False, 0, errs)

    c1 = asm.AddComponent5(inv_path, 0, "", False, "", 0.0, 0.0, 0.0)
    c2 = asm.AddComponent5(tb_path, 0, "", False, "", 0.0, 0.0, 0.0)

    # 上色區分: 自繪齒輪藍色 (0.12, 0.45, 0.85), Toolbox 齒輪橘紅色半透明 (0.95, 0.45, 0.10, trans=0.35)
    c1.MaterialPropertyValues = (0.12, 0.45, 0.85, 1.0, 1.0, 0.5, 0.4, 0.0, 0.0)
    c2.MaterialPropertyValues = (0.95, 0.40, 0.10, 1.0, 1.0, 0.5, 0.4, 0.35, 0.0)

    asm.ForceRebuild3(False)
    # 切換至前視圖 (*Front) 截圖
    asm.ShowNamedView2("*Front", 1)
    asm.ViewZoomtofit2()

    out_asm = os.path.join(ASM_DIR, "Compare_B4_N18.SLDASM")
    asm.Extension.SaveAs(out_asm, 0, 1, NULL_DISPATCH, errs, warns)

    img_full = os.path.join(FIG_DIR, "sw_B4_overlay_full.png")
    asm.SaveAs3(img_full, 0, 0)
    print(f"已儲存 B.4 疊合全圖: {img_full}")

    # 局部放大單齒區域 (0, 4.5mm) 附近
    asm.ViewZoomTo2(0.0025, -0.0022, 0.0, 0.0056, 0.0022, 0.0)
    img_zoom = os.path.join(FIG_DIR, "sw_B4_overlay_zoom.png")
    asm.SaveAs3(img_zoom, 0, 0)
    print(f"已儲存 B.4 單齒放大圖: {img_zoom}")

    sw.CloseDoc(asm.GetTitle)
    sw.CloseDoc(d1.GetTitle)
    sw.CloseDoc(d2.GetTitle)


def main():
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    sw.CloseAllDocuments(True)

    tb_n18 = make_tb_spur_gear(sw, "Planet2_N18_TB.SLDPRT", N=18, width_mm=4.0, bore_mm=3.0, backlash_mm=0.0)
    make_tb_spur_gear(sw, "Sun1_Planet1_N24_TB.SLDPRT", N=24, width_mm=4.0, bore_mm=4.0, backlash_mm=0.02)
    make_tb_spur_gear(sw, "Sun2_N36_TB.SLDPRT", N=36, width_mm=4.0, bore_mm=6.0, backlash_mm=0.02)
    make_tb_internal_gear(sw, "Ring_N72_TB.SLDPRT", N=72, width_mm=12.0, od_mm=44.0)
    print("\nToolbox 齒輪更新完成！")


if __name__ == "__main__":
    main()
