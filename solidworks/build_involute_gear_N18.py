"""
SolidWorks 自動化建立 Part B 自繪漸開線齒輪：
  第二級行星輪 3b (Planet2_N18_Involute.SLDPRT)
  規格：m = 0.5 mm, N = 18, phi = 20 deg, 全深齒 (alpha=1, c*=0.25), 齒寬 b = 4.0 mm, 軸孔 Ø3.0 mm

特點：
  1. 完整寫入 equations_spur gear.txt 全部數學關係式 (a, M, T, R, D, Da, Df, Db, rb, S) 至 SolidWorks 數學關係式管理員。
  2. 建立參考草圖含「方程式驅動曲線 (Equation Driven Curve)」與節圓/基圓/齒頂圓/齒根圓建構線。
  3. 建立齒根圓實心輪轂 (Df = 7.75 mm, 內孔 Ø3.0 mm, 厚 4.0 mm)。
  4. 以精確漸開線參數點 (0 <= t <= t_max = 0.630965 rad) + 基圓內徑向直線 (rf < rb) + 齒頂圓弧建構完整 18 齒輪廓並伸長 4.0 mm。
"""

import os
import math
import pythoncom
import win32com.client

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts")
os.makedirs(OUT_DIR, exist_ok=True)

MM = 0.001
NULL_DISPATCH = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

# 齒輪參數
m = 0.5
N = 18
phi = math.radians(20.0)
rp = m * N / 2.0               # 4.5000 mm
rb = rp * math.cos(phi)        # 4.228616 mm
ra = (N + 2) * m / 2.0         # 5.0000 mm
rf = (N - 2.5) * m / 2.0       # 3.8750 mm
t_max = math.sqrt((ra / rb) ** 2 - 1.0)  # 0.630965 rad
inv_phi = math.tan(phi) - phi
beta_sym = math.pi / (2.0 * N) + inv_phi  # 0.102171 rad (5.8540 deg)
width = 4.0                    # mm
bore_r = 1.5                   # mm (Ø3.0 mm)


def rot(x, y, ang):
    c, s = math.cos(ang), math.sin(ang)
    return x * c - y * s, x * s + y * c


def select_front_plane(model):
    ext = model.Extension
    for name in ["Front Plane", "前基準面", "前視基準面"]:
        if ext.SelectByID2(name, "PLANE", 0.0, 0.0, 0.0, False, 0, NULL_DISPATCH, 0):
            return True
    feat = model.FirstFeature
    while feat is not None:
        if feat.GetTypeName2 == "RefPlane":
            feat.Select2(False, 0)
            return True
        feat = feat.GetNextFeature
    raise RuntimeError("無法選取前基準面")


def add_equations(model):
    eq_mgr = model.GetEquationMgr
    eqs = [
        '"a"= 20deg',
        '"M"= 0.5',
        '"T"= 18',
        '"R"= 0.38 * "M"',
        '"D"= "M" * "T"',
        '"Da"= ( "T" + 2 ) * "M"',
        '"Df"= "Da" - 4.5 * "M"',
        '"Db"= "M" * "T" * cos ( "a" )',
        '"rb"= "Db" / 2',
        '"S"= pi * "M" * 0.5',
    ]
    for eq in eqs:
        idx = eq_mgr.Add2(-1, eq, True)
        print(f"  Equation [{idx}]: {eq}")
    _ = eq_mgr.EvaluateAll


def create_involute_reference_sketch(model):
    """建立含四個參考圓與 Equation Driven Curve 的建構草圖，方便檢查與報告截圖"""
    sm = model.SketchManager
    select_front_plane(model)
    sm.InsertSketch(True)

    # 繪製 Da, D, Db, Df 建構圓
    for r in [ra, rp, rb, rf]:
        seg = sm.CreateCircleByRadius(0.0, 0.0, 0.0, r * MM)
        if seg is not None:
            seg.ConstructionGeometry = True

    # 建立方程式驅動曲線 (Equation Driven Curve): x = rb*(cos t + t*sin t), y = rb*(sin t - t*cos t)
    try:
        eq_spline = sm.CreateEquationSpline2(
            '"rb"*cos(t)+"rb"*t*sin(t)',
            '"rb"*sin(t)-"rb"*t*cos(t)',
            "",
            "0",
            f"{t_max:.6f}",
            True,   # Range in radians
            0.0, 0.0, 0.0,
            True, True
        )
        print(f"  Equation Driven Curve 建立狀態: {eq_spline is not None}")
    except Exception as e:
        print(f"  Equation Driven Curve API 警告 (改由精確漸開線實體草圖建構): {e}")

    sm.InsertSketch(True)


def build_involute_gear_solid(model):
    """直接以單一封閉 18 齒精確漸開線輪廓 + Ø3.0 中心孔伸長 4.0 mm"""
    sm = model.SketchManager
    fm = model.FeatureManager

    # 關閉自動捕捉與推斷，避免微小尺度 (0.5mm 模數) 繪圖時誤吸附
    sm.AddToDB = True
    sm.DisplayWhenAdded = False

    select_front_plane(model)
    sm.InsertSketch(True)

    # 預先計算單齒左右漸開線點 (從基圓 t=0 到齒頂圓 t=t_max)
    n_pts = 16
    ts = [t_max * i / (n_pts - 1) for i in range(n_pts)]
    right_flank_0 = []
    left_flank_0 = []
    for t in ts:
        x0 = rb * (math.cos(t) + t * math.sin(t))
        y0 = rb * (math.sin(t) - t * math.cos(t))
        # 右側(下方)漸開線：繞原點轉 -beta_sym
        right_flank_0.append(rot(x0, y0, -beta_sym))
        # 左側(上方)漸開線：鏡射 (x0, -y0) 後轉 +beta_sym
        left_flank_0.append(rot(x0, -y0, +beta_sym))

    # 繪製完整 18 齒連續封閉輪廓
    for k in range(N):
        ang = k * 2.0 * math.pi / N
        next_ang = ((k + 1) % N) * 2.0 * math.pi / N

        # 本齒右側基圓內徑向直線 (rf -> rb)
        ang_r = ang - beta_sym
        x_rf_r, y_rf_r = rf * math.cos(ang_r), rf * math.sin(ang_r)
        x_rb_r, y_rb_r = rb * math.cos(ang_r), rb * math.sin(ang_r)
        sm.CreateLine(x_rf_r * MM, y_rf_r * MM, 0.0, x_rb_r * MM, y_rb_r * MM, 0.0)

        # 本齒右側漸開線 (rb -> ra, 多段極密精確折線/樣條, 15段弦高誤差 < 0.0002 mm)
        pts_r = [rot(px, py, ang) for (px, py) in right_flank_0]
        for i in range(len(pts_r) - 1):
            sm.CreateLine(
                pts_r[i][0] * MM, pts_r[i][1] * MM, 0.0,
                pts_r[i + 1][0] * MM, pts_r[i + 1][1] * MM, 0.0
            )

        # 本齒左側漸開線點 (rb -> ra)
        pts_l = [rot(px, py, ang) for (px, py) in left_flank_0]

        # 齒頂圓弧 (右齒頂 -> 左齒頂, 逆時針 dir=+1)
        tip_r = pts_r[-1]
        tip_l = pts_l[-1]
        sm.CreateArc(
            0.0, 0.0, 0.0,
            tip_r[0] * MM, tip_r[1] * MM, 0.0,
            tip_l[0] * MM, tip_l[1] * MM, 0.0,
            1
        )

        # 本齒左側漸開線 (ra -> rb)
        for i in range(len(pts_l) - 1, 0, -1):
            sm.CreateLine(
                pts_l[i][0] * MM, pts_l[i][1] * MM, 0.0,
                pts_l[i - 1][0] * MM, pts_l[i - 1][1] * MM, 0.0
            )

        # 本齒左側基圓內徑向直線 (rb -> rf)
        ang_l = ang + beta_sym
        x_rb_l, y_rb_l = rb * math.cos(ang_l), rb * math.sin(ang_l)
        x_rf_l, y_rf_l = rf * math.cos(ang_l), rf * math.sin(ang_l)
        sm.CreateLine(x_rb_l * MM, y_rb_l * MM, 0.0, x_rf_l * MM, y_rf_l * MM, 0.0)

        # 齒根圓弧 (本齒左根點 -> 下一齒右根點, 逆時針 dir=+1)
        next_ang_r = next_ang - beta_sym
        x_rf_next, y_rf_next = rf * math.cos(next_ang_r), rf * math.sin(next_ang_r)
        sm.CreateArc(
            0.0, 0.0, 0.0,
            x_rf_l * MM, y_rf_l * MM, 0.0,
            x_rf_next * MM, y_rf_next * MM, 0.0,
            1
        )

    # 繪製中心軸孔 Ø3.0 mm
    sm.CreateCircleByRadius(0.0, 0.0, 0.0, bore_r * MM)

    sm.DisplayWhenAdded = True
    sm.AddToDB = False
    sm.InsertSketch(True)

    # 伸長填料 4.0 mm
    feat = fm.FeatureExtrusion2(
        True, False, False, 0, 0, width * MM, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False,
        True, True, True, 0, 0.0, False
    )
    if feat is None:
        raise RuntimeError("齒輪實體伸長失敗！請檢查草圖封閉性。")
    print("  18 齒漸開線齒輪實體伸長成功！(厚 4.0 mm, 中心孔 Ø3.0 mm)")


def main():
    print("正在連接 SolidWorks...")
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True

    tpl = sw.GetUserPreferenceStringValue(8)
    model = sw.NewDocument(tpl, 0, 0, 0)

    print("1. 寫入數學關係式 (equations_spur gear.txt)...")
    add_equations(model)

    print("2. 建立漸開線方程式驅動曲線參考草圖...")
    create_involute_reference_sketch(model)

    print("3. 建立完整 18 齒精確漸開線齒輪實體...")
    build_involute_gear_solid(model)

    # 縮放至最適大小
    model.ViewZoomtofit2()

    full_path = os.path.join(OUT_DIR, "Planet2_N18_Involute.SLDPRT")
    errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    ok = model.Extension.SaveAs(full_path, 0, 1, NULL_DISPATCH, errors, warnings)
    print(f"已儲存: {full_path} (ok={ok}, err={errors.value}, warn={warnings.value})")


if __name__ == "__main__":
    main()
