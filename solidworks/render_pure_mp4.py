"""
重新由 SolidWorks 輸出「純畫面、無文字浮水印」的高畫質運動動畫：
  Clock_GearTrain_Motion.mp4 (1280x720, 30 fps, 6.5 秒, 12:00 -> 3:00)
使用暫存複本並暫時抑制結合來進行精確運動學逐幀渲染，完全不更動使用者的原始組合件。
"""

import os
import math
import shutil
import tempfile
import cv2
import numpy as np
from PIL import Image
import pythoncom
import win32com.client

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "Clock_GearTrain_Assembly.SLDASM")
TMP_ASM_PATH = os.path.join(BASE_DIR, "solidworks", "assembly", "_tmp_render_pure.SLDASM")
MP4_PATH = os.path.join(BASE_DIR, "Clock_GearTrain_Motion.mp4")

MM = 0.001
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


def suppress_all_mates(asm):
    feat = asm.FirstFeature
    while feat is not None:
        if feat.GetTypeName2 == "MateGroup":
            sub = feat.GetFirstSubFeature
            while sub is not None:
                try:
                    sub.SetSuppression2(0, 2, None)  # swSuppressFeature = 0
                except Exception:
                    pass
                sub = sub.GetNextSubFeature
        feat = feat.GetNextFeature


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


def main():
    shutil.copy2(ASM_PATH, TMP_ASM_PATH)
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True

    errs = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warns = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    asm = sw.OpenDoc6(TMP_ASM_PATH, 2, 0, "", errs, warns)
    sw.ActivateDoc3(asm.GetTitle, False, 0, errs)

    suppress_all_mates(asm)
    comps = get_comp_map(asm)
    asm.SetUserPreferenceToggle(196, False)  # 隱藏草圖
    asm.ShowNamedView2("*Front", 1)
    asm.ViewZoomtofit2()

    n_frames = 180
    fps = 30
    tmp_png = os.path.join(tempfile.gettempdir(), "sw_clock_pure_frame.png")

    writer = None
    print("開始渲染純畫面動畫 (180 幀, 1280x720, 30 fps, 無文字)...", flush=True)
    for i in range(n_frames + 1):
        frac = i / n_frames
        deg_in = 1080.0 * frac
        apply_kinematic_state(comps, math.radians(deg_in))
        asm.GraphicsRedraw2()
        asm.SaveAs3(tmp_png, 0, 0)

        pil_img = Image.open(tmp_png).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
        frame_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        if writer is None:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(MP4_PATH, fourcc, fps, (1280, 720))
        writer.write(frame_bgr)
        if i % 45 == 0:
            print(f"  進度: {i}/{n_frames} 幀", flush=True)

    # 結尾停頓 0.5 秒
    for _ in range(15):
        writer.write(frame_bgr)

    writer.release()
    if os.path.exists(tmp_png):
        os.remove(tmp_png)

    sw.CloseDoc(asm.GetTitle)
    if os.path.exists(TMP_ASM_PATH):
        os.remove(TMP_ASM_PATH)

    print(f"純動畫輸出完成: {MP4_PATH} ({os.path.getsize(MP4_PATH)/1024/1024:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
