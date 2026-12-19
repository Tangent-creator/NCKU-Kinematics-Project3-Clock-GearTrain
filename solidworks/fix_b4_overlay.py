"""
修正 Part B.4 疊合比對組合件 (Compare_B4_N18.SLDASM)：
將 Toolbox 正齒輪 (軸向為局部 +X) 旋轉 R_y(-90°) 對齊自繪漸開線齒輪 (軸向為 +Z)，
並上色區分 (自繪藍 vs Toolbox 橘半透明)，輸出全圖與單齒放大對比截圖。
"""

import os
import math
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS_DIR = os.path.join(BASE_DIR, "solidworks", "parts")
ASM_DIR = os.path.join(BASE_DIR, "solidworks", "assembly")
FIG_DIR = os.path.join(BASE_DIR, "figures")

NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def set_comp_transform(comp, R3x3, tx=0.0, ty=0.0, tz=0.0):
    """直接修改既有 Component2.Transform2.ArrayData"""
    data = (
        R3x3[0][0], R3x3[1][0], R3x3[2][0],
        R3x3[0][1], R3x3[1][1], R3x3[2][1],
        R3x3[0][2], R3x3[1][2], R3x3[2][2],
        tx, ty, tz,
        1.0, 0.0, 0.0, 0.0
    )
    xform = comp.Transform2
    xform.ArrayData = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)
    comp.Transform2 = xform


def tb_to_z_rot(theta_z=0.0):
    """將 Toolbox 局部 +X 軸對齊組合件 +Z 軸，再繞全域 +Z 旋轉 theta_z (rad)"""
    # R_y(-90°): local X -> +Z, local Y -> +Y, local Z -> -X
    # 再左乘 R_z(theta_z):
    # col0 (local X): [0, 0, 1]
    # col1 (local Y): [-sin(th), cos(th), 0]
    # col2 (local Z): [-cos(th), -sin(th), 0]
    c, s = math.cos(theta_z), math.sin(theta_z)
    return [
        [0.0, -s, -c],
        [0.0,  c, -s],
        [1.0, 0.0, 0.0],
    ]


def main():
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    sw.CloseAllDocuments(True)

    inv_path = os.path.join(PARTS_DIR, "Planet2_N18_Involute.SLDPRT")
    tb_path = os.path.join(PARTS_DIR, "Planet2_N18_TB.SLDPRT")
    asm_tpl = sw.GetUserPreferenceStringValue(9)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)

    d1 = sw.OpenDoc6(inv_path, 1, 1, "", errs, warns)
    d2 = sw.OpenDoc6(tb_path, 1, 1, "", errs, warns)
    asm = sw.NewDocument(asm_tpl, 0, 0, 0)

    c1 = asm.AddComponent5(inv_path, 0, "", False, "", 0.0, 0.0, 0.0)
    c2 = asm.AddComponent5(tb_path, 0, "", False, "", 0.0, 0.0, 0.0)

    # 將 c2 解除固定 (Float) 才能設 Transform
    c2.Select4(False, NULL_DISPATCH, False)
    asm.UnfixComponent()

    # 對齊軸向 (R_y(-90°))，微調 Z=0.00002m 讓端面視覺層次清楚，不與 Z=0 完全 Z-fighting
    set_comp_transform(c2, tb_to_z_rot(0.0), 0.0, 0.0, 0.00002)

    # 設定顏色：自繪藍 (不透明)、Toolbox 橘紅 (半透明 0.45)
    c1.SetMaterialPropertyValues2(
        win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (0.10, 0.42, 0.85, 1.0, 1.0, 0.5, 0.4, 0.0, 0.0)),
        1, None
    )
    c2.SetMaterialPropertyValues2(
        win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (0.95, 0.35, 0.08, 1.0, 1.0, 0.5, 0.4, 0.45, 0.0)),
        1, None
    )

    asm.ForceRebuild3(False)
    asm.ShowNamedView2("*Front", 1)
    asm.ViewZoomtofit2()

    out_asm = os.path.join(ASM_DIR, "Compare_B4_N18.SLDASM")
    asm.Extension.SaveAs(out_asm, 0, 1, NULL_DISPATCH, errs, warns)

    img_full = os.path.join(FIG_DIR, "sw_B4_overlay_full.png")
    asm.SaveAs3(img_full, 0, 0)
    print(f"已更新全圖: {img_full}")

    # 局部放大右側單齒 (+X 軸附近, 3.2mm ~ 5.3mm)
    asm.ViewZoomTo2(0.0032, -0.0016, 0.0, 0.0054, 0.0016, 0.0)
    img_zoom = os.path.join(FIG_DIR, "sw_B4_overlay_zoom.png")
    asm.SaveAs3(img_zoom, 0, 0)
    print(f"已更新單齒放大圖: {img_zoom}")

    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    main()
