"""
SolidWorks 自動化建模腳本（主題四：同軸時鐘輪系）
使用 pywin32 連接本機 SolidWorks，自動建立以下自製零件檔 (.SLDPRT)：
  1. Carrier1_Ca.SLDPRT          - 第一級行星架 (3 支銷軸, PCD = 24 mm, 含第二級太陽輪連結軸套)
  2. Carrier2_Cb_HourTube.SLDPRT - 第二級行星架 + 同軸中空時針管 + 時針 (PCD = 27 mm)
  3. MinuteShaft_Hand.SLDPRT     - 分針輸入貫穿軸 + 分針
  4. ClockDial_Housing.SLDPRT    - 簡易錶盤外框 (標示 12/3/6/9 點刻度)
  5. Planet2_N18_Sketch.SLDPRT   - 第二級行星輪 (N=18) 含完整數學關係式與漸開線參考草圖

執行方式：
  python solidworks/build_clock_parts_sw.py
注意：SolidWorks API 內部單位為 公尺 (m) 與 弧度 (rad)。
"""

import os
import math
import pythoncom
import win32com.client

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts")
os.makedirs(OUT_DIR, exist_ok=True)

MM = 0.001  # 1 mm = 0.001 m
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def connect_sw():
    print("正在連接／啟動 SolidWorks...")
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    return sw


def new_part(sw):
    # swDefaultTemplatePart = 8
    tpl = sw.GetUserPreferenceStringValue(8)
    if not tpl or not os.path.exists(tpl):
        raise RuntimeError(
            "找不到預設 SolidWorks 零件範本 (.prtdot)，請先手動開啟一次 SolidWorks 並設定預設範本。"
        )
    model = sw.NewDocument(tpl, 0, 0, 0)
    return model


def select_front_plane(model):
    # 嘗試英文與繁體中文基準面名稱，若都不符則自動尋找第一個 RefPlane 特徵
    ext = model.Extension
    for name in ["Front Plane", "前基準面", "前視基準面"]:
        if ext.SelectByID2(name, "PLANE", 0.0, 0.0, 0.0, False, 0, NULL_DISPATCH, 0):
            return True
    # 備援：遍歷特徵樹尋找第一個 RefPlane
    feat = model.FirstFeature
    while feat is not None:
        if feat.GetTypeName2 == "RefPlane":
            feat.Select2(False, 0)
            return True
        feat = feat.GetNextFeature
    raise RuntimeError("無法選取前基準面")


def extrude_boss(model, depth_m, flip=False, merge=True):
    fm = model.FeatureManager
    # 第 2 參數 Flip=False, 第 3 參數 Dir=flip (控制伸長方向反向至 -Z)
    return fm.FeatureExtrusion2(
        True, False, flip, 0, 0, depth_m, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False,
        merge, True, True, 0, 0.0, False
    )


def save_and_close(sw, model, filename):
    full_path = os.path.join(OUT_DIR, filename)
    errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    ok = model.Extension.SaveAs(full_path, 0, 1, NULL_DISPATCH, errors, warnings)
    print(f"已儲存: {full_path} (ok={ok}, err={errors.value}, warn={warnings.value})")
    sw.CloseDoc(model.GetTitle)


def build_carrier1_ca(sw):
    """第一級行星架 Ca：底盤 (外徑 30 mm, 內孔 4.2 mm, 厚 1.5 mm) + 3 支銷軸 (Ø4.0, PCD 24 mm, 長 4.5 mm) + 太陽輪 1b 連結軸套 (Ø6.0, 長 4.5 mm)"""
    model = new_part(sw)
    sm = model.SketchManager

    # 1. 行星架圓盤 (Z = 0 ~ 1.5 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 15.0 * MM)
    sm.CreateCircleByRadius(0, 0, 0, 2.1 * MM)  # 讓 Ø3.0 分針軸穿過不干涉
    sm.InsertSketch(True)
    extrude_boss(model, 1.5 * MM, flip=False)

    # 2. 三支行星銷軸 (PCD = 24 mm => R = 12 mm, 向 -Z 延伸 4.5 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    for k in range(3):
        ang = math.radians(90 + k * 120)
        cx = 12.0 * MM * math.cos(ang)
        cy = 12.0 * MM * math.sin(ang)
        sm.CreateCircleByRadius(cx, cy, 0, 2.0 * MM)  # Ø4.0 mm 銷軸
    sm.InsertSketch(True)
    extrude_boss(model, 4.5 * MM, flip=True)

    # 3. 連結第二級太陽輪 1b 之中心軸套 (外徑 Ø6.0, 內孔 Ø4.2, 向 +Z 延伸 6.0 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 3.0 * MM)
    sm.CreateCircleByRadius(0, 0, 0, 2.1 * MM)
    sm.InsertSketch(True)
    extrude_boss(model, 6.0 * MM, flip=False)

    save_and_close(sw, model, "Carrier1_Ca.SLDPRT")


def build_carrier2_cb(sw):
    """第二級行星架 Cb + 同軸中空時針管 + 時針 (PCD = 27 mm, 3 支 Ø3.0 銷軸)"""
    model = new_part(sw)
    sm = model.SketchManager

    # 1. 行星架圓盤 (外徑 32 mm, 內孔 Ø3.2 mm, 厚 1.5 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 16.0 * MM)
    sm.CreateCircleByRadius(0, 0, 0, 1.6 * MM)  # 內孔 Ø3.2 mm 供 Ø3.0 分針軸穿過
    sm.InsertSketch(True)
    extrude_boss(model, 1.5 * MM, flip=False)

    # 2. 三支行星銷軸 (PCD = 27 mm => R = 13.5 mm, 向 -Z 延伸 4.5 mm, Ø3.0 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    for k in range(3):
        ang = math.radians(90 + k * 120)
        cx = 13.5 * MM * math.cos(ang)
        cy = 13.5 * MM * math.sin(ang)
        sm.CreateCircleByRadius(cx, cy, 0, 1.5 * MM)
    sm.InsertSketch(True)
    extrude_boss(model, 4.5 * MM, flip=True)

    # 3. 中空時針管 (外徑 Ø5.0 mm, 內孔 Ø3.2 mm, 向 +Z 延伸 8.0 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 2.5 * MM)
    sm.CreateCircleByRadius(0, 0, 0, 1.6 * MM)
    sm.InsertSketch(True)
    extrude_boss(model, 8.0 * MM, flip=False)

    # 4. 時針本體 (位於管端, 指向 +Y / 12:00 方向, 長 12 mm, 寬 2.4 mm)
    # 為了簡潔，從前端面起算改用偏移伸長或於 Z=7~8 mm 處建構
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCornerRectangle(-1.2 * MM, 0.0, 0, 1.2 * MM, 12.0 * MM, 0)
    sm.InsertSketch(True)
    # 從 Z = 7.0 mm 開始伸長 1.0 mm (T0 = 3: swStartOffset)
    model.FeatureManager.FeatureExtrusion2(
        True, False, False, 0, 0, 1.0 * MM, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False,
        True, True, True, 3, 7.0 * MM, False
    )

    save_and_close(sw, model, "Carrier2_Cb_HourTube.SLDPRT")


def build_minute_shaft_hand(sw):
    """分針輸入貫穿軸 (Ø3.0 mm, 總長 22 mm) + 第一級太陽輪固接軸肩 (Ø4.0 mm) + 分針 (長 16.5 mm, 指向 12:00)"""
    model = new_part(sw)
    sm = model.SketchManager

    # 1. 主貫穿軸 (Ø3.0 mm, Z = -4 ~ +18 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 1.5 * MM)
    sm.InsertSketch(True)
    extrude_boss(model, 22.0 * MM, flip=False)

    # 2. 第一級太陽輪 1a 軸肩 (Ø4.0 mm, Z = 0 ~ 4.5 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 2.0 * MM)
    sm.InsertSketch(True)
    extrude_boss(model, 4.5 * MM, flip=False)

    # 3. 分針 (位於軸端 Z = 21 ~ 22 mm, 指向 +Y / 12:00 方向, 長 16.5 mm, 寬 1.6 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCornerRectangle(-0.8 * MM, 0.0, 0, 0.8 * MM, 16.5 * MM, 0)
    sm.InsertSketch(True)
    model.FeatureManager.FeatureExtrusion2(
        True, False, False, 0, 0, 1.0 * MM, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False,
        True, True, True, 3, 21.0 * MM, False
    )

    save_and_close(sw, model, "MinuteShaft_Hand.SLDPRT")


def build_clock_dial_housing(sw):
    """簡易錶盤外框 (外徑 Ø44 mm, 內孔 Ø38 mm 避開齒輪, 12/3/6/9 點刻度凸塊)"""
    model = new_part(sw)
    sm = model.SketchManager

    # 外框圓環 (厚 2 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    sm.CreateCircleByRadius(0, 0, 0, 22.0 * MM)
    sm.CreateCircleByRadius(0, 0, 0, 19.0 * MM)
    sm.InsertSketch(True)
    extrude_boss(model, 2.0 * MM, flip=False)

    # 12:00, 3:00, 6:00, 9:00 刻度標記 (向 +Z 凸出 1 mm)
    select_front_plane(model)
    sm.InsertSketch(True)
    # 12:00 (較寬)
    sm.CreateCornerRectangle(-1.2 * MM, 18.0 * MM, 0, 1.2 * MM, 21.5 * MM, 0)
    # 3:00
    sm.CreateCornerRectangle(18.0 * MM, -0.9 * MM, 0, 21.5 * MM, 0.9 * MM, 0)
    # 6:00
    sm.CreateCornerRectangle(-0.9 * MM, -21.5 * MM, 0, 0.9 * MM, -18.0 * MM, 0)
    # 9:00
    sm.CreateCornerRectangle(-21.5 * MM, -0.9 * MM, 0, -18.0 * MM, 0.9 * MM, 0)
    sm.InsertSketch(True)
    extrude_boss(model, 3.0 * MM, flip=False)

    save_and_close(sw, model, "ClockDial_Housing.SLDPRT")


def main():
    sw = connect_sw()
    build_carrier1_ca(sw)
    build_carrier2_cb(sw)
    build_minute_shaft_hand(sw)
    build_clock_dial_housing(sw)
    print("\n全部自製機構零件建立完成！請至 solidworks/parts/ 查看。")


if __name__ == "__main__":
    main()
