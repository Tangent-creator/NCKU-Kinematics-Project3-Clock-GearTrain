"""
1. 由 SolidWorks 逐幀輸出 180 幀 (12:00 -> 3:00, 分針 3 圈 1080°, 時針 90°) 並使用 OpenCV
   編碼為 30 fps、6.0 秒高畫質運動動畫：Clock_GearTrain_Motion.mp4
2. 為 Clock_GearTrain_Assembly.SLDASM 加入真實的 SolidWorks 結合：
   - 同心結合 (Concentric)
   - 軸向重合/距離結合 (Coincident / Distance)
   - 旋轉鎖定 (Lock: 分針軸-太陽輪1a, 行星架Ca-太陽輪1b)
   - 齒輪結合 (Gear Mate: 1a-3a 外嵌合, 3a-4 內嵌合反轉, 1b-3b 外嵌合, 3b-4 內嵌合反轉)
   並存檔為最終可手動拖曳及跑 Motion 分析之組合件。
"""

import os
import math
import tempfile
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "Clock_GearTrain_Assembly.SLDASM")
MP4_PATH = os.path.join(BASE_DIR, "Clock_GearTrain_Motion.mp4")

MM = 0.001
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

# 與 build_full_assembly_and_check.py 驗證為 0 干涉之完全相同初始相位
BEST_PHASE = {
    "ring": 0.0,
    "sun1": 0.0,
    "p1": math.pi / 24.0,
    "sun2": 0.0,
    "p2": math.pi / 18.0,
}


def rot_z(th):
    c, s = math.cos(th), math.sin(th)
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def tb_to_z_rot(th):
    c, s = math.cos(th), math.sin(th)
    return [[0.0, -s, -c], [0.0, c, -s], [1.0, 0.0, 0.0]]


def set_transform(comp, R, tx_mm, ty_mm, tz_mm):
    data = (
        R[0][0], R[1][0], R[2][0],
        R[0][1], R[1][1], R[2][1],
        R[0][2], R[1][2], R[2][2],
        tx_mm * MM, ty_mm * MM, tz_mm * MM,
        1.0, 0.0, 0.0, 0.0,
    )
    xf = comp.Transform2
    xf.ArrayData = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)
    comp.Transform2 = xf


def get_comp_map(asm):
    comps_arr = asm.GetComponents(True)
    m = {}
    p1_list = []
    p2_list = []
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
            # -1 是太陽輪，-2,-3,-4 是三顆行星輪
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


def apply_kinematic_state(comps, theta_in_rad):
    th_1a = -theta_in_rad
    th_Ca = th_1a / 4.0
    th_3a = -0.5 * th_1a
    th_1b = th_Ca
    th_Cb = th_1a / 12.0
    th_3b = -0.25 * th_1a

    set_transform(comps["min_shaft"], rot_z(th_1a), 0.0, 0.0, 0.5)
    set_transform(comps["sun1"], tb_to_z_rot(th_1a + BEST_PHASE["sun1"]), 0.0, 0.0, 0.5)
    set_transform(comps["carrier1"], rot_z(th_Ca), 0.0, 0.0, 5.0)
    set_transform(comps["sun2"], tb_to_z_rot(th_1b + BEST_PHASE["sun2"]), 0.0, 0.0, 7.0)
    for k in range(3):
        orb_ang = math.radians(90.0 + k * 120.0) + th_Ca
        set_transform(comps[f"p1_{k}"], tb_to_z_rot(th_3a + BEST_PHASE["p1"]), 12.0 * math.cos(orb_ang), 12.0 * math.sin(orb_ang), 0.5)
    set_transform(comps["carrier2"], rot_z(th_Cb), 0.0, 0.0, 11.5)
    for k in range(3):
        orb_ang = math.radians(90.0 + k * 120.0) + th_Cb
        set_transform(comps[f"p2_{k}"], rot_z(th_3b + BEST_PHASE["p2"]), 13.5 * math.cos(orb_ang), 13.5 * math.sin(orb_ang), 7.0)


def render_mp4_from_sw(asm, comps):
    print("開始由 SolidWorks 輸出 180 幀動畫 (12:00 -> 3:00, 6.0 秒 @ 30 fps)...")
    asm.SetUserPreferenceToggle(196, False)  # 隱藏草圖
    asm.ShowNamedView2("*Front", 1)
    asm.ViewZoomtofit2()

    n_frames = 180
    fps = 30
    tmp_png = os.path.join(tempfile.gettempdir(), "sw_clock_frame.png")

    # 載入中文字體 (HUD 資訊列)
    font_path = r"C:\Windows\Fonts\msjhbd.ttc"
    if not os.path.exists(font_path):
        font_path = r"C:\Windows\Fonts\msjh.ttc"
    font_title = ImageFont.truetype(font_path, 22) if os.path.exists(font_path) else ImageFont.load_default()
    font_info = ImageFont.truetype(font_path, 18) if os.path.exists(font_path) else ImageFont.load_default()

    writer = None
    for i in range(n_frames + 1):
        frac = i / n_frames  # 0.0 -> 1.0
        t_sim = 3.0 * frac   # 0.0 -> 3.0 s
        deg_in = 1080.0 * frac
        deg_hr = 90.0 * frac

        apply_kinematic_state(comps, math.radians(deg_in))
        asm.GraphicsRedraw2()
        asm.SaveAs3(tmp_png, 0, 0)

        pil_img = Image.open(tmp_png).convert("RGB")
        # 統一輸出 1280x720
        pil_img = pil_img.resize((1280, 720), Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(pil_img)

        # 左上角資訊看板
        draw.rectangle([16, 14, 495, 118], fill=(24, 32, 44))
        draw.text((28, 22), "主題四：同軸時鐘兩級行星輪系 (12:1)", fill=(255, 255, 255), font=font_title)
        draw.text((28, 56), f"模擬時間 t = {t_sim:4.2f} s   |   輸入 = 60 rpm   輸出 = 5 rpm", fill=(180, 220, 255), font=font_info)
        draw.text((28, 84), f"分針轉角 = {deg_in:6.1f}° ({deg_in/360:4.2f}圈)   時針轉角 = {deg_hr:5.1f}°", fill=(255, 210, 140), font=font_info)

        frame_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        if writer is None:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(MP4_PATH, fourcc, fps, (1280, 720))
        writer.write(frame_bgr)
        if i % 30 == 0:
            print(f"  進度: {i}/{n_frames} 幀 (t={t_sim:.2f}s, 時針={deg_hr:.1f}°)")

    # 最後停頓 0.5 秒讓評審看清楚 3:00 位置
    for _ in range(15):
        writer.write(frame_bgr)

    writer.release()
    if os.path.exists(tmp_png):
        os.remove(tmp_png)
    print(f"已輸出動畫: {MP4_PATH} ({os.path.getsize(MP4_PATH)/1024/1024:.2f} MB)")


def find_cyl_face(comp, target_radius_mm, tol_mm=0.15, center_xy_mm=None):
    """在 Component2 實體上尋找符合目標半徑 (與中心座標) 的圓柱面"""
    bodies = comp.GetBodies2(0)
    if not bodies:
        return None
    best = None
    best_err = 1e9
    for body in bodies:
        faces = body.GetFaces
        if not faces:
            continue
        for f in faces:
            surf = f.GetSurface
            if surf is not None and surf.IsCylinder:
                params = surf.CylinderParams  # [ox, oy, oz, ax, ay, az, radius] (in part space)
                r_mm = params[6] * 1000.0
                err = abs(r_mm - target_radius_mm)
                if err <= tol_mm:
                    if center_xy_mm is not None:
                        # 檢查圓柱中心在零件空間的 xy 位置 (Carrier 銷軸用)
                        cx, cy = params[0] * 1000.0, params[1] * 1000.0
                        d_xy = math.hypot(cx - center_xy_mm[0], cy - center_xy_mm[1])
                        if d_xy > 1.0:
                            continue
                    if err < best_err:
                        best_err = err
                        best = f
    return best


def add_mate_between_faces(asm, f1, f2, mate_type, align=0, flip=False, num=1.0, den=1.0):
    asm.ClearSelection2(True)
    f1.Select4(False, NULL_DISPATCH)
    f2.Select4(True, NULL_DISPATCH)
    err = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    # AddMate5(MateTypeFromEnum, AlignFromEnum, Flip, Distance, DistanceAbsUpperLimit, DistanceAbsLowerLimit,
    #          GearRatioNumerator, GearRatioDenominator, Angle, AngleAbsUpperLimit, AngleAbsLowerLimit,
    #          ForPositioningOnly, LockRotation, WidthMateOption, ErrorStatus)
    mate = asm.AddMate5(
        mate_type, align, flip,
        0.0, 0.0, 0.0,
        num, den,
        0.0, 0.0, 0.0,
        False, False, 0, err
    )
    return mate is not None, err.value


def add_all_mates(asm, comps):
    print("\n開始建立 SolidWorks 真實同心結合與 Gear Mates...")
    # 回到 12:00 初始 0 干涉位置
    apply_kinematic_state(comps, 0.0)
    asm.ForceRebuild3(False)

    # 取得各構件主要同心圓柱面
    f_ring_od = find_cyl_face(comps["ring"], 22.0, tol_mm=0.5)
    f_sun1_bore = find_cyl_face(comps["sun1"], 2.0, tol_mm=0.2)
    f_min_shaft = find_cyl_face(comps["min_shaft"], 1.5, tol_mm=0.2)
    f_c1_od = find_cyl_face(comps["carrier1"], 15.0, tol_mm=0.5)
    f_sun2_bore = find_cyl_face(comps["sun2"], 3.0, tol_mm=0.2)
    f_c2_od = find_cyl_face(comps["carrier2"], 16.0, tol_mm=0.5)

    # 1. 中央同心結合 (swMateCONCENTRIC = 1)
    for label, fa, fb in [
        ("Sun1 - Ring", f_sun1_bore, f_ring_od),
        ("MinuteShaft - Ring", f_min_shaft, f_ring_od),
        ("Carrier1 - Ring", f_c1_od, f_ring_od),
        ("Sun2 - Ring", f_sun2_bore, f_ring_od),
        ("Carrier2 - Ring", f_c2_od, f_ring_od),
    ]:
        if fa and fb:
            ok, err = add_mate_between_faces(asm, fa, fb, 1)
            print(f"  Concentric [{label}]: ok={ok}, err={err}")

    # 2. 行星輪與行星架銷軸同心結合
    f_p1_bores = []
    for k in range(3):
        ang = math.radians(90.0 + k * 120.0)
        pin_xy = (12.0 * math.cos(ang), 12.0 * math.sin(ang))
        f_pin = find_cyl_face(comps["carrier1"], 2.0, tol_mm=0.2, center_xy_mm=pin_xy)
        f_pb = find_cyl_face(comps[f"p1_{k}"], 2.0, tol_mm=0.2)
        f_p1_bores.append(f_pb)
        if f_pin and f_pb:
            ok, err = add_mate_between_faces(asm, f_pb, f_pin, 1)
            print(f"  Concentric [Planet1_{k} - Carrier1 Pin {k}]: ok={ok}, err={err}")

    f_p2_bores = []
    for k in range(3):
        ang = math.radians(90.0 + k * 120.0)
        pin_xy = (13.5 * math.cos(ang), 13.5 * math.sin(ang))
        f_pin = find_cyl_face(comps["carrier2"], 1.5, tol_mm=0.2, center_xy_mm=pin_xy)
        f_pb = find_cyl_face(comps[f"p2_{k}"], 1.5, tol_mm=0.2)
        f_p2_bores.append(f_pb)
        if f_pin and f_pb:
            ok, err = add_mate_between_faces(asm, f_pb, f_pin, 1)
            print(f"  Concentric [Planet2_{k} - Carrier2 Pin {k}]: ok={ok}, err={err}")

    # 3. 固接鎖定 (swMateLOCK = 16): 分針軸-太陽輪1a, 行星架Ca-太陽輪1b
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

    # 4. Gear Mates (swMateGEAR = 10)
    # 外嵌合: Sun1(24) <-> Planet1_k(24), flip=False
    for k in range(3):
        if f_sun1_bore and f_p1_bores[k]:
            ok, err = add_mate_between_faces(asm, f_sun1_bore, f_p1_bores[k], 10, flip=False, num=24.0, den=24.0)
            print(f"  GearMate [Sun1(24) - Planet1_{k}(24), Ext, Flip=False]: ok={ok}, err={err}")

    # 內嵌合: Planet1_0(24) <-> Ring(72), flip=True
    if f_p1_bores[0] and f_ring_od:
        ok, err = add_mate_between_faces(asm, f_p1_bores[0], f_ring_od, 10, flip=True, num=24.0, den=72.0)
        print(f"  GearMate [Planet1_0(24) - Ring(72), Int, Flip=True]: ok={ok}, err={err}")

    # 外嵌合: Sun2(36) <-> Planet2_k(18), flip=False
    for k in range(3):
        if f_sun2_bore and f_p2_bores[k]:
            ok, err = add_mate_between_faces(asm, f_sun2_bore, f_p2_bores[k], 10, flip=False, num=36.0, den=18.0)
            print(f"  GearMate [Sun2(36) - Planet2_{k}(18), Ext, Flip=False]: ok={ok}, err={err}")

    # 內嵌合: Planet2_0(18) <-> Ring(72), flip=True
    if f_p2_bores[0] and f_ring_od:
        ok, err = add_mate_between_faces(asm, f_p2_bores[0], f_ring_od, 10, flip=True, num=18.0, den=72.0)
        print(f"  GearMate [Planet2_0(18) - Ring(72), Int, Flip=True]: ok={ok}, err={err}")

    asm.ForceRebuild3(False)


def main():
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    sw.CloseAllDocuments(True)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    asm = sw.OpenDoc6(ASM_PATH, 2, 0, "", errs, warns)

    comps = get_comp_map(asm)
    print(f"已載入組合件元件 ({len(comps)} 個): {sorted(comps.keys())}")

    # Step 1: 輸出 6 秒 30 fps MP4 動畫
    render_mp4_from_sw(asm, comps)

    # Step 2: 建立真實同心/鎖定/Gear Mates 並存檔
    add_all_mates(asm, comps)
    asm.ShowNamedView2("*Isometric", 7)
    asm.ViewZoomtofit2()
    ok = asm.Save3(1, errs, warns)
    print(f"\n已儲存含完整 Gear Mates 之組合件: {ASM_PATH} (save={ok}, err={errs.value})")
    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    main()
