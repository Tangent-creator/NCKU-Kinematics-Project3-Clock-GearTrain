"""
產生專題作業三（主題四：同軸時鐘輪系）書面報告所需之高解析度工程圖表：
1. fig1_kinematic_schematic.png  - 兩級 Type A 同軸時鐘行星輪系簡圖（含標註輸入/輸出/固定構件）
2. fig2_involute_profile_N18.png - N3b=18 自繪漸開線齒形幾何構造圖（標示基圓、節圓、齒頂圓、齒根圓、對稱角與齒根過渡區）
3. fig3_clock_motion_theory.png  - 理論運動學驗證圖（各構件角速度與 0~3 秒分針/時針轉角軌跡，驗證 12:00 -> 3:00）
"""

import os
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# 設定中文字體 (Windows 常見微軟正黑體)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "figures")
os.makedirs(OUT_DIR, exist_ok=True)


# =============================================================================
# 圖 1：兩級 Type A 同軸時鐘行星輪系簡圖 (Kinematic Schematic)
# =============================================================================
def draw_kinematic_schematic():
    fig, ax = plt.subplots(figsize=(11, 5.8), dpi=200)
    ax.set_xlim(-1.0, 11.5)
    ax.set_ylim(-3.6, 3.8)
    ax.set_aspect("equal")
    ax.axis("off")

    # 中心軸線 (點劃線)
    ax.plot([-0.6, 11.0], [0, 0], linestyle="-.", color="#555555", linewidth=1.2)
    ax.text(11.05, 0, "同軸中心線", va="center", ha="left", fontsize=9, color="#555555")

    def draw_gear_symbol(x, y_low, y_high, color="#1f4e79", lw=2.5, label=None, label_pos="top"):
        ax.plot([x, x], [y_low, y_high], color=color, linewidth=lw)
        # 齒輪端面短橫線
        cap = 0.14
        ax.plot([x - cap, x + cap], [y_low, y_low], color=color, linewidth=lw)
        ax.plot([x - cap, x + cap], [y_high, y_high], color=color, linewidth=lw)
        if label:
            if label_pos == "top":
                ax.text(x, y_high + 0.18, label, ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=color)
            elif label_pos == "bottom":
                ax.text(x, y_low - 0.18, label, ha="center", va="top", fontsize=9.5, fontweight="bold", color=color)

    # 顏色定義
    c_in = "#c0392b"     # 輸入 (分針軸 + 1a)
    c_s1 = "#2980b9"     # 第一級行星輪 3a
    c_mid = "#d35400"    # 中間級 (Ca + 1b)
    c_s2 = "#27ae60"     # 第二級行星輪 3b (自繪)
    c_out = "#8e44ad"    # 輸出 (Cb + 時針管)
    c_fix = "#2c3e50"    # 固定內齒環 4

    # 1. 輸入分針軸 & 第一級太陽輪 1a (N=24, r=0.8)
    ax.plot([0.2, 2.5], [0, 0], color=c_in, linewidth=3.5)
    # 貫穿至右側指針面 (同軸分針軸，細軸穿過時針管)
    ax.plot([2.5, 10.2], [0, 0], color=c_in, linewidth=2.0, linestyle="-")
    draw_gear_symbol(2.5, -0.8, 0.8, color=c_in, label="1a (N=24)\n太陽輪", label_pos="bottom")
    # 分針符號
    ax.annotate("", xy=(10.2, 1.35), xytext=(10.2, 0.0),
                arrowprops=dict(arrowstyle="-|>", color=c_in, lw=2.5))
    ax.text(10.35, 1.15, "分針 (輸入)\n60 rpm", color=c_in, fontsize=9.5, fontweight="bold")
    ax.annotate("輸入軸\n60 rpm", xy=(0.7, 0.05), xytext=(0.2, 1.1),
                arrowprops=dict(arrowstyle="->", color=c_in, lw=1.5),
                fontsize=9.5, fontweight="bold", color=c_in, ha="center")

    # 2. 第一級行星輪 3a (N=24, 上下各畫一個代表 n=3)
    draw_gear_symbol(2.5, 0.8, 2.4, color=c_s1, label="3a (N=24, n=3)", label_pos="top")
    draw_gear_symbol(2.5, -2.4, -0.8, color=c_s1)

    # 3. 第一級行星架 Ca -> 連接至第二級太陽輪 1b (N=36, r=1.2)
    ax.plot([2.5, 4.1], [1.6, 1.6], color=c_mid, linewidth=2.2)
    ax.plot([2.5, 4.1], [-1.6, -1.6], color=c_mid, linewidth=2.2)
    ax.plot([4.1, 4.1], [-1.6, 1.6], color=c_mid, linewidth=2.2)
    # 軸套連接到 1b
    ax.plot([4.1, 5.7], [0.22, 0.22], color=c_mid, linewidth=2.5)
    ax.plot([4.1, 5.7], [-0.22, -0.22], color=c_mid, linewidth=2.5)
    ax.text(4.85, 0.45, "Ca = 1b\n(15 rpm)", ha="center", va="bottom", fontsize=9, fontweight="bold", color=c_mid)
    draw_gear_symbol(5.7, -1.2, 1.2, color=c_mid, label="1b (N=36)\n太陽輪", label_pos="bottom")

    # 4. 第二級行星輪 3b (N=18, 自繪, r=0.6)
    draw_gear_symbol(5.7, 1.2, 2.4, color=c_s2, label="3b (N=18, 自繪, n=3)", label_pos="top")
    draw_gear_symbol(5.7, -2.4, -1.2, color=c_s2)

    # 5. 第二級行星架 Cb -> 連接至同軸時針管 (中空管包覆分針軸)
    ax.plot([5.7, 7.5], [1.8, 1.8], color=c_out, linewidth=2.2)
    ax.plot([5.7, 7.5], [-1.8, -1.8], color=c_out, linewidth=2.2)
    ax.plot([7.5, 7.5], [-1.8, 1.8], color=c_out, linewidth=2.2)
    # 時針中空管
    ax.plot([7.5, 9.5], [0.22, 0.22], color=c_out, linewidth=2.8)
    ax.plot([7.5, 9.5], [-0.22, -0.22], color=c_out, linewidth=2.8)
    ax.text(8.45, -0.55, "Cb 時針管\n(輸出 5 rpm)", ha="center", va="top", fontsize=9.5, fontweight="bold", color=c_out)
    # 時針符號
    ax.annotate("", xy=(9.5, 0.95), xytext=(9.5, 0.22),
                arrowprops=dict(arrowstyle="-|>", color=c_out, lw=3.0))
    ax.text(8.65, 1.0, "時針 (輸出)\n5 rpm (同向)", color=c_out, fontsize=9.5, fontweight="bold", ha="center")

    # 6. 共用固定內齒環 4 (N=72, r=2.4)
    # 上方內齒環
    ax.plot([1.8, 6.4], [2.4, 2.4], color=c_fix, linewidth=2.5)
    ax.plot([1.8, 6.4], [2.75, 2.75], color=c_fix, linewidth=2.5)
    ax.plot([1.8, 1.8], [2.4, 2.75], color=c_fix, linewidth=2.5)
    ax.plot([6.4, 6.4], [2.4, 2.75], color=c_fix, linewidth=2.5)
    # 下方內齒環
    ax.plot([1.8, 6.4], [-2.4, -2.4], color=c_fix, linewidth=2.5)
    ax.plot([1.8, 6.4], [-2.75, -2.75], color=c_fix, linewidth=2.5)
    ax.plot([1.8, 1.8], [-2.4, -2.75], color=c_fix, linewidth=2.5)
    ax.plot([6.4, 6.4], [-2.4, -2.75], color=c_fix, linewidth=2.5)
    # 固定接地斜線
    for gx in np.linspace(2.0, 6.2, 12):
        ax.plot([gx, gx + 0.18], [2.75, 2.98], color=c_fix, linewidth=1.2)
        ax.plot([gx, gx + 0.18], [-2.75, -2.98], color=c_fix, linewidth=1.2)
    ax.text(4.1, 3.15, "共用固定內齒環 4 (N4 = 72, 固定於殼體, ω4 = 0)",
            ha="center", va="bottom", fontsize=10, fontweight="bold", color=c_fix)

    # 級別標示框
    ax.text(2.5, -3.35, "第一級 Type A (R1 = 4)", ha="center", va="center",
            fontsize=10, fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#eaf2f8", ec="#2980b9"))
    ax.text(5.7, -3.35, "第二級 Type A (R2 = 3)", ha="center", va="center",
            fontsize=10, fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#eafaf1", ec="#27ae60"))
    ax.text(9.4, -3.35, "總減速比 R = 4 × 3 = 12 : 1 (同軸同向)", ha="center", va="center",
            fontsize=9.5, fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#f5eef8", ec="#8e44ad"))

    plt.title("兩級 Type A 行星輪系（共用內齒環）同軸時鐘運動簡圖", fontsize=13, fontweight="bold", pad=10)
    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig1_kinematic_schematic.png")
    plt.savefig(path, dpi=200)
    plt.close()
    print(f"Saved: {path}")


# =============================================================================
# 圖 2：N3b = 18 自繪漸開線單齒與全齒輪幾何構造圖
# =============================================================================
def draw_involute_profile():
    m = 0.5
    N = 18
    phi = math.radians(20.0)
    rp = m * N / 2.0
    rb = rp * math.cos(phi)
    ra = (N + 2) * m / 2.0
    rf = (N - 2.5) * m / 2.0
    t_max = math.sqrt((ra / rb) ** 2 - 1.0)
    inv_phi = math.tan(phi) - phi
    beta_sym = math.pi / (2 * N) + inv_phi

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.6), dpi=200)

    # --- 左圖：完整 18 齒漸開線齒輪 ---
    t = np.linspace(0, t_max, 80)
    x_inv = rb * (np.cos(t) + t * np.sin(t))
    y_inv = rb * (np.sin(t) - t * np.cos(t))

    # 旋轉使齒中心線對齊 +x 軸 (下齒面為 -beta_sym 處出發，上齒面為 +beta_sym 鏡射)
    def rot(x, y, ang):
        c, s = math.cos(ang), math.sin(ang)
        return x * c - y * s, x * s + y * c

    # 右(下)側漸開線: 繞原點旋轉 -beta_sym
    xr, yr = rot(x_inv, y_inv, -beta_sym)
    # 左(上)側漸開線: 鏡射 (x, -y) 再旋轉 +beta_sym
    xl, yl = rot(x_inv, -y_inv, +beta_sym)

    for k in range(N):
        ang = k * 2 * math.pi / N
        # 繪製漸開線兩側
        rx1, ry1 = rot(xr, yr, ang)
        lx1, ly1 = rot(xl, yl, ang)
        ax1.plot(rx1, ry1, color="#1f4e79", lw=1.2)
        ax1.plot(lx1, ly1, color="#1f4e79", lw=1.2)
        # 基圓到齒根圓徑向線
        r_ang_r = ang - beta_sym
        r_ang_l = ang + beta_sym
        ax1.plot([rf * math.cos(r_ang_r), rb * math.cos(r_ang_r)],
                 [rf * math.sin(r_ang_r), rb * math.sin(r_ang_r)], color="#c0392b", lw=1.1)
        ax1.plot([rf * math.cos(r_ang_l), rb * math.cos(r_ang_l)],
                 [rf * math.sin(r_ang_l), rb * math.sin(r_ang_l)], color="#c0392b", lw=1.1)
        # 齒頂圓弧
        a_tip_r = math.atan2(ry1[-1], rx1[-1])
        a_tip_l = math.atan2(ly1[-1], lx1[-1])
        if a_tip_l < a_tip_r:
            a_tip_l += 2 * math.pi
        th_tip = np.linspace(a_tip_r, a_tip_l, 10)
        ax1.plot(ra * np.cos(th_tip), ra * np.sin(th_tip), color="#1f4e79", lw=1.2)
        # 齒根圓弧 (連到下一齒)
        next_ang_r = (k + 1) * 2 * math.pi / N - beta_sym
        th_root = np.linspace(r_ang_l, next_ang_r, 10)
        ax1.plot(rf * np.cos(th_root), rf * np.sin(th_root), color="#c0392b", lw=1.1)

    # 參考圓
    th_all = np.linspace(0, 2 * math.pi, 300)
    ax1.plot(rp * np.cos(th_all), rp * np.sin(th_all), "--", color="#27ae60", lw=1.0, label=f"節圓 D={2*rp:.2f} mm")
    ax1.plot(rb * np.cos(th_all), rb * np.sin(th_all), ":", color="#e67e22", lw=1.1, label=f"基圓 Db={2*rb:.3f} mm")
    ax1.set_aspect("equal")
    ax1.set_xlim(-5.8, 5.8)
    ax1.set_ylim(-5.8, 5.8)
    ax1.set_title("第二級行星輪 3b (N=18, m=0.5 mm) 全齒輪廓", fontsize=11, fontweight="bold")
    ax1.set_xlabel("X (mm)")
    ax1.set_ylabel("Y (mm)")
    ax1.legend(loc="upper right", fontsize=8.5)
    ax1.grid(True, linestyle=":", alpha=0.4)

    # --- 右圖：單齒局部放大與參數標註 ---
    ax2.plot(xr, yr, color="#1f4e79", lw=2.4, label="漸開線齒廓 (0 <= t <= 0.6310 rad)")
    ax2.plot(xl, yl, color="#1f4e79", lw=2.4)
    # 齒根徑向直線段 (基圓內)
    ax2.plot([rf * math.cos(-beta_sym), rb * math.cos(-beta_sym)],
             [rf * math.sin(-beta_sym), rb * math.sin(-beta_sym)],
             color="#c0392b", lw=2.4, label="基圓內徑向直線段 (rf < rb)")
    ax2.plot([rf * math.cos(beta_sym), rb * math.cos(beta_sym)],
             [rf * math.sin(beta_sym), rb * math.sin(beta_sym)],
             color="#c0392b", lw=2.4)
    # 齒頂圓弧
    a_r = math.atan2(yr[-1], xr[-1])
    a_l = math.atan2(yl[-1], xl[-1])
    th_t = np.linspace(a_r, a_l, 30)
    ax2.plot(ra * np.cos(th_t), ra * np.sin(th_t), color="#1f4e79", lw=2.4)

    # 參考圓弧
    th_arc = np.linspace(-0.32, 0.32, 120)
    ax2.plot(ra * np.cos(th_arc), ra * np.sin(th_arc), "-.", color="#7f8c8d", lw=1.0, label=f"齒頂圓 ra={ra:.3f} mm")
    ax2.plot(rp * np.cos(th_arc), rp * np.sin(th_arc), "--", color="#27ae60", lw=1.3, label=f"節圓 rp={rp:.3f} mm")
    ax2.plot(rb * np.cos(th_arc), rb * np.sin(th_arc), ":", color="#e67e22", lw=1.6, label=f"基圓 rb={rb:.4f} mm")
    ax2.plot(rf * np.cos(th_arc), rf * np.sin(th_arc), "-.", color="#c0392b", lw=1.0, label=f"齒根圓 rf={rf:.3f} mm")

    # 齒對稱中心線
    ax2.plot([3.5, 5.3], [0, 0], "-.", color="#2c3e50", lw=1.1)
    ax2.text(5.15, 0.04, "齒對稱中心線", fontsize=8.5, color="#2c3e50")
    # 標示半對稱角
    ax2.plot([0, rb * math.cos(beta_sym)], [0, rb * math.sin(beta_sym)], "--", color="#8e44ad", lw=1.0)
    ax2.annotate(f"半對稱角 β_sym = {math.degrees(beta_sym):.2f}°\n= π/(2N) + inv(20°)",
                 xy=(rb * math.cos(beta_sym), rb * math.sin(beta_sym)),
                 xytext=(3.75, 0.85),
                 arrowprops=dict(arrowstyle="->", color="#8e44ad", lw=1.2),
                 fontsize=8.5, color="#8e44ad", fontweight="bold")
    ax2.annotate("t = t_max = 0.6310 rad\n(齒頂圓交點)",
                 xy=(xl[-1], yl[-1]), xytext=(4.35, 0.55),
                 arrowprops=dict(arrowstyle="->", color="#1f4e79", lw=1.2),
                 fontsize=8.5, color="#1f4e79")

    ax2.set_aspect("equal")
    ax2.set_xlim(3.6, 5.45)
    ax2.set_ylim(-1.15, 1.25)
    ax2.set_title("單齒漸開線局部放大與基圓內齒廓處理", fontsize=11, fontweight="bold")
    ax2.set_xlabel("X (mm)")
    ax2.set_ylabel("Y (mm)")
    ax2.legend(loc="lower right", fontsize=8)
    ax2.grid(True, linestyle=":", alpha=0.4)

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig2_involute_profile_N18.png")
    plt.savefig(path, dpi=200)
    plt.close()
    print(f"Saved: {path}")


# =============================================================================
# 圖 3：理論角速度與 0~3 秒時鐘指針檢驗圖
# =============================================================================
def draw_motion_theory():
    t = np.linspace(0, 3.0, 301)
    w_1a = np.full_like(t, 360.0)    # 60 rpm = 360 deg/s
    w_Ca = np.full_like(t, 90.0)     # 15 rpm = 90 deg/s
    w_Cb = np.full_like(t, 30.0)     # 5 rpm = 30 deg/s
    w_3a = np.full_like(t, -180.0)   # -30 rpm = -180 deg/s
    w_3b = np.full_like(t, -90.0)    # -15 rpm = -90 deg/s

    theta_min = 360.0 * t
    theta_hr = 30.0 * t

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), dpi=200)

    # 左圖：各構件理論角速度
    ax1.plot(t, w_1a, color="#c0392b", lw=2.2, label="輸入：分針軸 1a (+360°/s, +60 rpm)")
    ax1.plot(t, w_Ca, color="#d35400", lw=2.0, linestyle="--", label="中間級：Ca = 1b (+90°/s, +15 rpm)")
    ax1.plot(t, w_Cb, color="#8e44ad", lw=2.4, label="輸出：時針管 Cb (+30°/s, +5 rpm)")
    ax1.plot(t, w_3a, color="#2980b9", lw=1.8, linestyle="-.", label="第一級行星輪 3a (-180°/s, -30 rpm)")
    ax1.plot(t, w_3b, color="#27ae60", lw=1.8, linestyle=":", label="第二級行星輪 3b (-90°/s, -15 rpm)")
    ax1.axhline(0, color="#333333", lw=0.8)
    ax1.set_title("各構件理論絕對角速度 (輸入 = 60 rpm)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("時間 t (s)")
    ax1.set_ylabel("角速度 ω (deg/s)")
    ax1.set_xlim(0, 3.0)
    ax1.set_ylim(-230, 420)
    ax1.legend(loc="center right", fontsize=8.2)
    ax1.grid(True, linestyle=":", alpha=0.5)

    # 右圖：分針與時針累計轉角 (12:00 -> 3:00)
    ax2.plot(t, theta_min, color="#c0392b", lw=2.2, label="分針累計轉角 θ_min (3秒轉 1080° = 3圈)")
    ax2.plot(t, theta_hr, color="#8e44ad", lw=2.5, label="時針累計轉角 θ_hr (3秒轉 90° = 3:00)")
    ax2.scatter([3.0, 3.0], [1080.0, 90.0], color=["#c0392b", "#8e44ad"], zorder=5, s=45)
    ax2.annotate("t = 3.0 s\n分針 = 1080° (3圈, 回到 12)", xy=(3.0, 1080), xytext=(1.45, 920),
                 arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.3),
                 fontsize=8.5, color="#c0392b", fontweight="bold")
    ax2.annotate("t = 3.0 s\n時針 = 90.0° (精確指向 3:00)", xy=(3.0, 90), xytext=(1.45, 250),
                 arrowprops=dict(arrowstyle="->", color="#8e44ad", lw=1.3),
                 fontsize=8.5, color="#8e44ad", fontweight="bold")
    ax2.set_title("時鐘檢驗工況：12:00 啟動後 3 秒轉角驗證", fontsize=11, fontweight="bold")
    ax2.set_xlabel("時間 t (s)")
    ax2.set_ylabel("累計轉角 θ (deg)")
    ax2.set_xlim(0, 3.15)
    ax2.set_ylim(-40, 1180)
    ax2.legend(loc="upper left", fontsize=8.5)
    ax2.grid(True, linestyle=":", alpha=0.5)

    plt.tight_layout()
    path = os.path.join(OUT_DIR, "fig3_clock_motion_theory.png")
    plt.savefig(path, dpi=200)
    plt.close()
    print(f"Saved: {path}")


if __name__ == "__main__":
    draw_kinematic_schematic()
    draw_involute_profile()
    draw_motion_theory()
