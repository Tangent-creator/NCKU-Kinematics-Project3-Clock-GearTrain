"""
快速建立 Clock_GearTrain_Assembly.SLDASM 之同心、鎖定與 Gear Mates
改用 Exact Coordinate SelectByID2("", "FACE", x, y, z, ...) 直接點選圓柱面，0.1 秒完成不遍歷面陣列！
"""

import os
import math
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "Clock_GearTrain_Assembly.SLDASM")
MM = 0.001
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def sel_face(asm, x_mm, y_mm, z_mm, append=False):
    return asm.Extension.SelectByID2("", "FACE", x_mm * MM, y_mm * MM, z_mm * MM, append, 1, NULL_DISPATCH, 0)


def add_mate(asm, pt1, pt2, mate_type, flip=False, num=1.0, den=1.0, label=""):
    asm.ClearSelection2(True)
    ok1 = sel_face(asm, pt1[0], pt1[1], pt1[2], append=False)
    ok2 = sel_face(asm, pt2[0], pt2[1], pt2[2], append=True)
    if not (ok1 and ok2):
        print(f"  [SKIP] {label}: sel=({ok1},{ok2})")
        return False
    err = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    m = asm.AddMate5(mate_type, 0, flip, 0, 0, 0, num, den, 0, 0, 0, False, False, 0, err)
    print(f"  {label}: ok={m is not None}, err={err.value}")
    return m is not None


def main():
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    sw.CloseAllDocuments(True)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    asm = sw.OpenDoc6(ASM_PATH, 2, 0, "", errs, warns)

    # 已知精確圓柱面上之 3D 座標 (mm):
    p_ring_od   = (22.0, 0.0, 6.0)     # Ring_N72 外圓柱面 R=22, Z in [0,12]
    p_sun1_bore = (2.0, 0.0, 2.5)      # Sun1 內孔 R=2.0, Z in [0.5,4.5]
    p_min_shaft = (1.5, 0.0, 16.0)     # 分針軸 R=1.5, Z in [0.5,22.5]
    p_c1_od     = (15.0, 0.0, 5.75)    # Carrier1 圓盤外圓 R=15, Z in [5.0,6.5]
    p_sun2_bore = (3.0, 0.0, 9.0)      # Sun2 內孔 R=3.0, Z in [7.0,11.0]
    p_c2_od     = (16.0, 0.0, 12.25)   # Carrier2 圓盤外圓 R=16, Z in [11.5,13.0]

    # 行星輪中心孔座標 (k=0 在 90° 即 (0, R))
    p_p1_bores = []
    for k in range(3):
        ang = math.radians(90.0 + k * 120.0)
        cx, cy = 12.0 * math.cos(ang), 12.0 * math.sin(ang)
        p_p1_bores.append((cx + 2.0, cy, 2.5))

    p_p2_bores = []
    for k in range(3):
        ang = math.radians(90.0 + k * 120.0)
        cx, cy = 13.5 * math.cos(ang), 13.5 * math.sin(ang)
        p_p2_bores.append((cx + 1.5, cy, 9.0))

    print("=== 1. 同心結合 (Concentric) ===")
    add_mate(asm, p_sun1_bore, p_ring_od, 1, label="Concentric Sun1-Ring")
    add_mate(asm, p_min_shaft, p_ring_od, 1, label="Concentric MinShaft-Ring")
    add_mate(asm, p_c1_od, p_ring_od, 1, label="Concentric Carrier1-Ring")
    add_mate(asm, p_sun2_bore, p_ring_od, 1, label="Concentric Sun2-Ring")
    add_mate(asm, p_c2_od, p_ring_od, 1, label="Concentric Carrier2-Ring")

    print("=== 2. 齒輪結合 (Gear Mates) ===")
    for k in range(3):
        add_mate(asm, p_sun1_bore, p_p1_bores[k], 10, flip=False, num=24.0, den=24.0, label=f"Gear Sun1-P1_{k} (24:24 Ext)")
    add_mate(asm, p_p1_bores[0], p_ring_od, 10, flip=True, num=24.0, den=72.0, label="Gear P1_0-Ring (24:72 Int Rev)")
    for k in range(3):
        add_mate(asm, p_sun2_bore, p_p2_bores[k], 10, flip=False, num=36.0, den=18.0, label=f"Gear Sun2-P2_{k} (36:18 Ext)")
    add_mate(asm, p_p2_bores[0], p_ring_od, 10, flip=True, num=18.0, den=72.0, label="Gear P2_0-Ring (18:72 Int Rev)")

    asm.ForceRebuild3(False)
    asm.ShowNamedView2("*Isometric", 7)
    asm.ViewZoomtofit2()
    ok = asm.Save3(1, errs, warns)
    print(f"存檔完成: save={ok}, err={errs.value}")
    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    main()
