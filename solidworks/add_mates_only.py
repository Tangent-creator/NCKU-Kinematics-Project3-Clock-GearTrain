"""
為 Clock_GearTrain_Assembly.SLDASM 建立全部真實 SolidWorks 結合：
  - 同心結合 (Concentric)
  - 旋轉鎖定 (Lock: 分針軸-太陽輪1a, 行星架Ca-太陽輪1b)
  - 齒輪結合 (Gear Mate: 1a-3a 外嵌合, 3a-4 內嵌合反轉, 1b-3b 外嵌合, 3b-4 內嵌合反轉)
並存檔。
"""

import os
import math
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "Clock_GearTrain_Assembly.SLDASM")

MM = 0.001
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def get_comp_map(asm):
    comps_arr = asm.GetComponents(True)
    m = {}
    p1_list, p2_list = [], []
    for c in comps_arr:
        name = c.Name2
        if name.startswith("Ring_N72"):
            m["ring"] = c
        elif name.startswith("ClockDial"):
            m["dial"] = c
        elif name.startswith("MinuteShaft"):
            m["min_shaft"] = c
        elif name.startswith("Carrier1"):
            m["carrier1"] = c
        elif name.startswith("Carrier2"):
            m["carrier2"] = c
        elif name.startswith("Sun2_N36"):
            m["sun2"] = c
        elif name.startswith("Sun1_Planet1_N24"):
            if name.endswith("-1"):
                m["sun1"] = c
            else:
                p1_list.append(c)
        elif name.startswith("Planet2_N18"):
            p2_list.append(c)
    p1_list.sort(key=lambda c: c.Name2)
    p2_list.sort(key=lambda c: c.Name2)
    for k, c in enumerate(p1_list):
        m[f"p1_{k}"] = c
    for k, c in enumerate(p2_list):
        m[f"p2_{k}"] = c
    return m


def find_cyl_face(comp, target_radius_mm, tol_mm=0.25, center_xy_mm=None):
    bodies = comp.GetBodies2(0)
    if not bodies:
        return None
    best = None
    best_err = 1e9
    for body in bodies:
        faces = body.GetFaces()
        if not faces:
            continue
        for f in faces:
            surf = f.GetSurface
            if surf is not None and surf.IsCylinder:
                params = surf.CylinderParams
                r_mm = params[6] * 1000.0
                err = abs(r_mm - target_radius_mm)
                if err <= tol_mm:
                    if center_xy_mm is not None:
                        cx, cy = params[0] * 1000.0, params[1] * 1000.0
                        if math.hypot(cx - center_xy_mm[0], cy - center_xy_mm[1]) > 1.2:
                            continue
                    if err < best_err:
                        best_err = err
                        best = f
                        if err < 0.05:
                            return best
    return best


def add_mate_between_faces(asm, f1, f2, mate_type, align=0, flip=False, num=1.0, den=1.0):
    asm.ClearSelection2(True)
    # 在組合件中選取 Entity (IEntity.Select4)
    f1.Select4(False, NULL_DISPATCH)
    f2.Select4(True, NULL_DISPATCH)
    err = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    mate = asm.AddMate5(
        mate_type, align, flip,
        0.0, 0.0, 0.0,
        num, den,
        0.0, 0.0, 0.0,
        False, False, 0, err
    )
    return mate is not None, err.value


def main():
    print("正在連接 SolidWorks...", flush=True)
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    print("正在關閉舊文件...", flush=True)
    sw.CloseAllDocuments(True)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    print("正在開啟組合件...", flush=True)
    asm = sw.OpenDoc6(ASM_PATH, 2, 0, "", errs, warns)
    comps = get_comp_map(asm)
    print(f"已取得 {len(comps)} 個元件，開始尋找圓柱面...", flush=True)

    f_ring_od = find_cyl_face(comps["ring"], 22.0, tol_mm=0.5)
    f_sun1_bore = find_cyl_face(comps["sun1"], 2.0, tol_mm=0.25)
    f_min_shaft = find_cyl_face(comps["min_shaft"], 1.5, tol_mm=0.25)
    f_c1_od = find_cyl_face(comps["carrier1"], 15.0, tol_mm=0.5)
    f_sun2_bore = find_cyl_face(comps["sun2"], 3.0, tol_mm=0.25)
    f_c2_od = find_cyl_face(comps["carrier2"], 16.0, tol_mm=0.5)

    print("=== 1. 同心結合 (Concentric) ===")
    for label, fa, fb in [
        ("Sun1 - Ring", f_sun1_bore, f_ring_od),
        ("MinuteShaft - Ring", f_min_shaft, f_ring_od),
        ("Carrier1 - Ring", f_c1_od, f_ring_od),
        ("Sun2 - Ring", f_sun2_bore, f_ring_od),
        ("Carrier2 - Ring", f_c2_od, f_ring_od),
    ]:
        if fa and fb:
            ok, err = add_mate_between_faces(asm, fa, fb, 1)
            print(f"  {label}: ok={ok}, err={err}")
        else:
            print(f"  [WARN] 找不到圓柱面: {label} ({fa is not None}, {fb is not None})")

    f_p1_bores = []
    for k in range(3):
        ang = math.radians(90.0 + k * 120.0)
        pin_xy = (12.0 * math.cos(ang), 12.0 * math.sin(ang))
        f_pin = find_cyl_face(comps["carrier1"], 2.0, tol_mm=0.25, center_xy_mm=pin_xy)
        f_pb = find_cyl_face(comps[f"p1_{k}"], 2.0, tol_mm=0.25)
        f_p1_bores.append(f_pb)
        if f_pin and f_pb:
            ok, err = add_mate_between_faces(asm, f_pb, f_pin, 1)
            print(f"  Planet1_{k} - Carrier1 Pin {k}: ok={ok}, err={err}")

    f_p2_bores = []
    for k in range(3):
        ang = math.radians(90.0 + k * 120.0)
        pin_xy = (13.5 * math.cos(ang), 13.5 * math.sin(ang))
        f_pin = find_cyl_face(comps["carrier2"], 1.5, tol_mm=0.25, center_xy_mm=pin_xy)
        f_pb = find_cyl_face(comps[f"p2_{k}"], 1.5, tol_mm=0.25)
        f_p2_bores.append(f_pb)
        if f_pin and f_pb:
            ok, err = add_mate_between_faces(asm, f_pb, f_pin, 1)
            print(f"  Planet2_{k} - Carrier2 Pin {k}: ok={ok}, err={err}")

    print("\n=== 2. 固接鎖定 (Lock) ===")
    for label, c1, c2 in [
        ("Lock MinuteShaft - Sun1", comps["min_shaft"], comps["sun1"]),
        ("Lock Carrier1 - Sun2", comps["carrier1"], comps["sun2"]),
    ]:
        asm.ClearSelection2(True)
        c1.Select4(False, NULL_DISPATCH, False)
        c2.Select4(True, NULL_DISPATCH, False)
        err = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        mate = asm.AddMate5(16, 0, False, 0, 0, 0, 1, 1, 0, 0, 0, False, False, 0, err)
        print(f"  {label}: ok={mate is not None}, err={err.value}")

    print("\n=== 3. 齒輪結合 (Gear Mates) ===")
    for k in range(3):
        if f_sun1_bore and f_p1_bores[k]:
            ok, err = add_mate_between_faces(asm, f_sun1_bore, f_p1_bores[k], 10, flip=False, num=24.0, den=24.0)
            print(f"  GearMate Sun1(24)-Planet1_{k}(24) Ext: ok={ok}, err={err}")

    if f_p1_bores[0] and f_ring_od:
        ok, err = add_mate_between_faces(asm, f_p1_bores[0], f_ring_od, 10, flip=True, num=24.0, den=72.0)
        print(f"  GearMate Planet1_0(24)-Ring(72) Int(Rev): ok={ok}, err={err}")

    for k in range(3):
        if f_sun2_bore and f_p2_bores[k]:
            ok, err = add_mate_between_faces(asm, f_sun2_bore, f_p2_bores[k], 10, flip=False, num=36.0, den=18.0)
            print(f"  GearMate Sun2(36)-Planet2_{k}(18) Ext: ok={ok}, err={err}")

    if f_p2_bores[0] and f_ring_od:
        ok, err = add_mate_between_faces(asm, f_p2_bores[0], f_ring_od, 10, flip=True, num=18.0, den=72.0)
        print(f"  GearMate Planet2_0(18)-Ring(72) Int(Rev): ok={ok}, err={err}")

    asm.ForceRebuild3(False)
    asm.ShowNamedView2("*Isometric", 7)
    asm.ViewZoomtofit2()
    ok = asm.Save3(1, errs, warns)
    print(f"\n已儲存含完整結合之組合件: {ASM_PATH} (save={ok}, err={errs.value})")
    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    main()
