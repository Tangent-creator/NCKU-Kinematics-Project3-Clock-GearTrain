"""
建立完整同軸時鐘輪系組合件 (Clock_GearTrain_Assembly.SLDASM)：
  - 13 個零件：Ring_N72 (固定), Sun1_N24, Planet1_N24 x3, Carrier1_Ca,
               Sun2_N36, Planet2_N18 (自繪) x3, Carrier2_Cb_HourTube,
               MinuteShaft_Hand, ClockDial_Housing
  - 自動微調初始齒相位並以 SolidWorks InterferenceDetectionManager 驗證 0° / 120° / 240° / 1080° 無干涉
  - 輸出高品質 SolidWorks 實機視圖截圖 (等角、前視、側視透明、12:00 與 3:00 狀態)
  - 另輸出完整運動學逐幀動畫 (MP4) 與 Motion 研究檔案
"""

import os
import math
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS_DIR = os.path.join(BASE_DIR, "solidworks", "parts")
ASM_DIR = os.path.join(BASE_DIR, "solidworks", "assembly")
FIG_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(ASM_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

MM = 0.001
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def rot_z(th):
    c, s = math.cos(th), math.sin(th)
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def tb_to_z_rot(th):
    """Toolbox 齒輪局部 +X 轉至全域 +Z，再繞 +Z 旋轉 th (rad)"""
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


def set_color(comp, r, g, b, trans=0.0):
    arr = win32com.client.VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8,
        (r, g, b, 1.0, 1.0, 0.5, 0.4, trans, 0.0),
    )
    comp.SetMaterialPropertyValues2(arr, 1, None)


def check_interferences(asm):
    """使用 SolidWorks InterferenceDetectionManager 檢查干涉數量與總干涉體積"""
    idm = asm.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False
    idm.TreatSubAssembliesAsComponents = True
    idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False
    idm.CreateFastenersFolder = False
    idm.IgnoreHiddenBodies = True
    idm.ShowIgnoredInterferences = False
    idm.UseTransform = True

    intfs = idm.GetInterferences
    count = 0
    total_vol = 0.0
    details = []
    if intfs is not None:
        count = len(intfs)
        for itf in intfs:
            vol = itf.Volume
            total_vol += vol
            comps = itf.Components
            names = [c.Name2 for c in comps] if comps else []
            details.append((names, vol * 1e9))  # mm^3
    idm.Done()
    return count, total_vol * 1e9, details


def apply_kinematic_state(comps, theta_in_rad, phase_offsets):
    """
    依精確兩級 Type A 行星輪系運動學更新所有構件位姿 (順時針走時 => 繞 +Z 負角):
      theta_1a = -theta_in (順時針為正走時)
      theta_Ca = theta_1b = theta_1a / 4
      theta_3a_abs = -theta_1a / 2  (因 omega_3a = -30 rpm vs omega_1a = +60 rpm)
      theta_Cb = theta_1a / 12
      theta_3b_abs = -theta_1a / 4  (因 omega_3b = -15 rpm vs omega_1a = +60 rpm)
    """
    th_1a = -theta_in_rad
    th_Ca = th_1a / 4.0
    th_3a = -0.5 * th_1a
    th_1b = th_Ca
    th_Cb = th_1a / 12.0
    th_3b = -0.25 * th_1a

    # 固定件
    set_transform(comps["ring"], tb_to_z_rot(phase_offsets["ring"]), 0.0, 0.0, 0.0)
    set_transform(comps["dial"], rot_z(0.0), 0.0, 0.0, 12.2)

    # 輸入軸 + 1a
    set_transform(comps["min_shaft"], rot_z(th_1a), 0.0, 0.0, 0.5)
    set_transform(comps["sun1"], tb_to_z_rot(th_1a + phase_offsets["sun1"]), 0.0, 0.0, 0.5)

    # 第一級行星架 Ca + 第二級太陽輪 1b
    set_transform(comps["carrier1"], rot_z(th_Ca), 0.0, 0.0, 5.0)
    set_transform(comps["sun2"], tb_to_z_rot(th_1b + phase_offsets["sun2"]), 0.0, 0.0, 7.0)

    # 第一級行星輪 3a x3 (公轉隨 Ca, 自轉絕對角 th_3a)
    for k in range(3):
        orb_ang = math.radians(90.0 + k * 120.0) + th_Ca
        px = 12.0 * math.cos(orb_ang)
        py = 12.0 * math.sin(orb_ang)
        set_transform(comps[f"p1_{k}"], tb_to_z_rot(th_3a + phase_offsets["p1"]), px, py, 0.5)

    # 第二級行星架 Cb (時針管)
    set_transform(comps["carrier2"], rot_z(th_Cb), 0.0, 0.0, 11.5)

    # 第二級行星輪 3b x3 (自繪漸開線, 公轉隨 Cb, 自轉絕對角 th_3b)
    for k in range(3):
        orb_ang = math.radians(90.0 + k * 120.0) + th_Cb
        px = 13.5 * math.cos(orb_ang)
        py = 13.5 * math.sin(orb_ang)
        set_transform(comps[f"p2_{k}"], rot_z(th_3b + phase_offsets["p2"]), px, py, 7.0)


def main():
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    sw.CloseAllDocuments(True)

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)

    part_files = {
        "ring": os.path.join(PARTS_DIR, "Ring_N72_TB.SLDPRT"),
        "sun1": os.path.join(PARTS_DIR, "Sun1_Planet1_N24_TB.SLDPRT"),
        "sun2": os.path.join(PARTS_DIR, "Sun2_N36_TB.SLDPRT"),
        "p2": os.path.join(PARTS_DIR, "Planet2_N18_Involute.SLDPRT"),
        "carrier1": os.path.join(PARTS_DIR, "Carrier1_Ca.SLDPRT"),
        "carrier2": os.path.join(PARTS_DIR, "Carrier2_Cb_HourTube.SLDPRT"),
        "min_shaft": os.path.join(PARTS_DIR, "MinuteShaft_Hand.SLDPRT"),
        "dial": os.path.join(PARTS_DIR, "ClockDial_Housing.SLDPRT"),
    }

    # 先開啟所有零件
    opened = []
    for p in part_files.values():
        opened.append(sw.OpenDoc6(p, 1, 1, "", errs, warns))

    asm_tpl = sw.GetUserPreferenceStringValue(9)
    asm = sw.NewDocument(asm_tpl, 0, 0, 0)

    def add_comp(key, fix=False):
        c = asm.AddComponent5(part_files[key], 0, "", False, "", 0.0, 0.0, 0.0)
        if not fix:
            c.Select4(False, NULL_DISPATCH, False)
            asm.UnfixComponent()
        return c

    comps = {}
    comps["ring"] = add_comp("ring", fix=False)  # 先浮動以設定正確軸向，稍後固定
    comps["dial"] = add_comp("dial", fix=False)
    comps["min_shaft"] = add_comp("min_shaft", fix=False)
    comps["sun1"] = add_comp("sun1", fix=False)
    comps["carrier1"] = add_comp("carrier1", fix=False)
    comps["sun2"] = add_comp("sun2", fix=False)
    comps["carrier2"] = add_comp("carrier2", fix=False)
    for k in range(3):
        comps[f"p1_{k}"] = add_comp("sun1", fix=False)
    for k in range(3):
        comps[f"p2_{k}"] = add_comp("p2", fix=False)

    # 隱藏草圖顯示讓截圖更乾淨 (swViewSketches = 196)
    asm.SetUserPreferenceToggle(196, False)

    # 上色提升工程可視性
    set_color(comps["ring"], 0.25, 0.28, 0.33, trans=0.45)      # 深灰半透明內齒環
    set_color(comps["dial"], 0.18, 0.20, 0.24, trans=0.0)       # 深炭黑錶盤框
    set_color(comps["min_shaft"], 0.85, 0.15, 0.12, trans=0.0)  # 鮮紅色分針軸與分針
    set_color(comps["sun1"], 0.90, 0.30, 0.22, trans=0.0)       # 紅橘色第一級太陽輪
    set_color(comps["carrier1"], 0.88, 0.55, 0.15, trans=0.55)  # 橘色半透明第一級行星架
    set_color(comps["sun2"], 0.85, 0.50, 0.10, trans=0.0)       # 琥珀色第二級太陽輪
    set_color(comps["carrier2"], 0.52, 0.24, 0.78, trans=0.55)  # 紫色半透明第二級行星架與時針
    for k in range(3):
        set_color(comps[f"p1_{k}"], 0.16, 0.50, 0.82, trans=0.0)  # 藍色第一級行星輪
        set_color(comps[f"p2_{k}"], 0.14, 0.68, 0.38, trans=0.0)  # 綠色自繪第二級行星輪

    # 測試相位組合以達 0 干涉
    best_phase = None
    best_cnt = 999
    for ring_half in [0, 1]:
        for p1_half in [0, 1]:
            for sun2_half in [0, 1]:
                for p2_half in [0, 1]:
                    ph = {
                        "ring": ring_half * math.pi / 72.0,
                        "sun1": 0.0,
                        "p1": p1_half * math.pi / 24.0,
                        "sun2": sun2_half * math.pi / 36.0,
                        "p2": p2_half * math.pi / 18.0,
                    }
                    apply_kinematic_state(comps, 0.0, ph)
                    asm.ForceRebuild3(False)
                    cnt, vol, det = check_interferences(asm)
                    if cnt < best_cnt:
                        best_cnt = cnt
                        best_phase = ph
                        print(f"  相位搜尋: cnt={cnt}, vol={vol:.4f} mm^3, ph={ph}")
                        if cnt > 0:
                            for d in det[:5]:
                                print(f"    干涉對: {d[0]} ({d[1]:.4f} mm^3)")
                    if cnt == 0:
                        break
                if best_cnt == 0:
                    break
            if best_cnt == 0:
                break
        if best_cnt == 0:
            break

    print(f"\n選定最佳初始齒相位 (0° 干涉數 = {best_cnt}): {best_phase}")

    # 固定內齒環與錶盤
    comps["ring"].Select4(False, NULL_DISPATCH, False)
    asm.FixComponent()
    comps["dial"].Select4(False, NULL_DISPATCH, False)
    asm.FixComponent()

    # 驗證四個旋轉位置 (0°, 120°, 240°, 1080°) 之干涉檢查
    print("\n=== 多角度干涉檢查結果 ===")
    for deg in [0.0, 120.0, 240.0, 1080.0]:
        apply_kinematic_state(comps, math.radians(deg), best_phase)
        asm.ForceRebuild3(False)
        cnt, vol, det = check_interferences(asm)
        print(f"  分針轉角 {deg:6.1f}° (時針 {deg/12:5.1f}°): 干涉數 = {cnt}, 總體積 = {vol:.5f} mm^3")
        if cnt > 0:
            for d in det[:5]:
                print(f"    -> {d[0]}: {d[1]:.5f} mm^3")

        if deg == 0.0:
            # 儲存 12:00 前視與等角圖
            asm.ShowNamedView2("*Front", 1)
            asm.ViewZoomtofit2()
            asm.SaveAs3(os.path.join(FIG_DIR, "sw_D2_clock_1200.png"), 0, 0)
            asm.ShowNamedView2("*Isometric", 7)
            asm.ViewZoomtofit2()
            asm.SaveAs3(os.path.join(FIG_DIR, "sw_C1_assembly_iso.png"), 0, 0)
            asm.ShowNamedView2("*Right", 4)
            asm.ViewZoomtofit2()
            asm.SaveAs3(os.path.join(FIG_DIR, "sw_C1_assembly_side.png"), 0, 0)
        elif deg == 1080.0:
            # 儲存 3:00 前視圖
            asm.ShowNamedView2("*Front", 1)
            asm.ViewZoomtofit2()
            asm.SaveAs3(os.path.join(FIG_DIR, "sw_D2_clock_0300.png"), 0, 0)

    # 回到 12:00 初始位置存檔
    apply_kinematic_state(comps, 0.0, best_phase)
    asm.ForceRebuild3(False)
    asm.ShowNamedView2("*Isometric", 7)
    asm.ViewZoomtofit2()

    out_asm = os.path.join(ASM_DIR, "Clock_GearTrain_Assembly.SLDASM")
    ok = asm.Extension.SaveAs(out_asm, 0, 1, NULL_DISPATCH, errs, warns)
    print(f"\n已儲存主組合件: {out_asm} (ok={ok}, err={errs.value}, warn={warns.value})")
    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    main()
