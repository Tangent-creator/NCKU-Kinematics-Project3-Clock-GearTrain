"""
產生精簡、清晰、僅保留必要資訊之專題圖表：
1. fig1_kinematic_schematic.png  - 兩級 Type A 同軸時鐘輪系簡圖
2. fig2_involute_profile_N18.png - N=18 漸開線齒形與基圓內齒廓簡圖
3. fig3_clock_motion_theory.png  - 輸入/輸出/行星輪角速度與 0~3 秒轉角驗證圖
"""

import os
import math
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "figures")
os.makedirs(OUT_DIR, exist_ok=True)


def draw_kinematic_schematic():
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=160)
    ax.set_xlim(-0.5, 10.6)
    ax.set_ylim(-3.35, 3.45)
    ax.set_aspect("equal")
    ax.axis("off")

    # 中心線
    ax.plot([-0.2, 10.0], [0, 0], linestyle="-.", color="#666666", lw=1.0)

    def gear(x, y1, y2, lw=2.2):
        ax.plot([x, x], [y1, y2], color="#222222", lw=lw)
        ax.plot([x - 0.12, x + 0.12], [y1, y1], color="#222222", lw=lw)
        ax.plot([x - 0.12, x + 0.12], [y2, y2], color="#222222", lw=lw)

    # 輸入軸與 1a
    ax.plot([0.3, 9.4], [0, 0], color="#c0392b", lw=2.4)
    gear(2.2, -0.75, 0.75)
    ax.text(1.92, -0.55, "1a (N=24)\n太陽輪", ha="right", va="center", fontsize=9)
    ax.text(0.85, 0.30, "輸入：分針軸\n(60 rpm)", ha="center", va="bottom", fontsize=9, color="#c0392b", fontweight="bold")
    ax.annotate("", xy=(9.4, 1.1), xytext=(9.4, 0), arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2.0))
    ax.text(9.58, 0.92, "分針", fontsize=9, color="#c0392b", fontweight="bold")

    # 第一級行星輪 3a
    gear(2.2, 0.75, 2.25)
    gear(2.2, -2.25, -0.75)
    ax.text(2.42, 1.88, "3a (N=24)", ha="left", va="center", fontsize=9)

    # 第一級行星架 Ca -> 第二級太陽輪 1b
    ax.plot([2.2, 3.8, 3.8, 2.2], [1.5, 1.5, -1.5, -1.5], color="#2980b9", lw=1.8)
    ax.plot([3.8, 5.4], [0.2, 0.2], color="#2980b9", lw=2.0)
    ax.plot([3.8, 5.4], [-0.2, -0.2], color="#2980b9", lw=2.0)
    ax.text(4.6, 0.36, "Ca = 1b", ha="center", va="bottom", fontsize=9, color="#2980b9")
    gear(5.4, -1.12, 1.12)
    ax.text(5.12, -0.75, "1b (N=36)\n太陽輪", ha="right", va="center", fontsize=9)

    # 第二級行星輪 3b
    gear(5.4, 1.12, 2.25)
    gear(5.4, -2.25, -1.12)
    ax.text(5.15, 1.88, "3b (N=18)", ha="right", va="center", fontsize=9)

    # 第二級行星架 Cb -> 時針管
    ax.plot([5.4, 7.0, 7.0, 5.4], [1.68, 1.68, -1.68, -1.68], color="#27ae60", lw=1.8)
    ax.plot([7.0, 8.7], [0.22, 0.22], color="#27ae60", lw=2.2)
    ax.plot([7.0, 8.7], [-0.22, -0.22], color="#27ae60", lw=2.2)
    ax.text(7.85, -0.45, "輸出：時針管 Cb\n(5 rpm)", ha="center", va="top", fontsize=9, color="#27ae60", fontweight="bold")
    ax.annotate("", xy=(8.7, 0.85), xytext=(8.7, 0.22), arrowprops=dict(arrowstyle="->", color="#27ae60", lw=2.2))
    ax.text(8.52, 0.88, "時針", ha="right", va="center", fontsize=9, color="#27ae60", fontweight="bold")

    # 固定內齒環 4
    for sgn in [1, -1]:
        ax.plot([1.6, 6.0], [sgn * 2.25, sgn * 2.25], color="#333333", lw=2.0)
        ax.plot([1.6, 6.0], [sgn * 2.55, sgn * 2.55], color="#333333", lw=2.0)
        ax.plot([1.6, 1.6], [sgn * 2.25, sgn * 2.55], color="#333333", lw=2.0)
        ax.plot([6.0, 6.0], [sgn * 2.25, sgn * 2.55], color="#333333", lw=2.0)
        for gx in np.linspace(1.8, 5.8, 10):
            ax.plot([gx, gx + 0.15], [sgn * 2.55, sgn * 2.75], color="#333333", lw=1.0)
    ax.text(3.8, 2.90, "固定內齒環 4 (N=72, 固定)", ha="center", va="bottom", fontsize=9.5, fontweight="bold")

    ax.text(2.2, -2.92, "第一級 Type A (4:1)", ha="center", va="top", fontsize=9.5)
    ax.text(5.4, -2.92, "第二級 Type A (3:1)", ha="center", va="top", fontsize=9.5)

    plt.title("兩級 Type A 行星輪系簡圖（總減速比 12:1）", fontsize=11.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig1_kinematic_schematic.png"), dpi=160)
    plt.close()


def draw_involute_profile():
    m, N = 0.5, 18
    phi = math.radians(20.0)
    rp = m * N / 2.0
    rb = rp * math.cos(phi)
    ra = (N + 2) * m / 2.0
    rf = (N - 2.5) * m / 2.0
    t_max = math.sqrt((ra / rb) ** 2 - 1.0)
    beta_sym = math.pi / (2 * N) + (math.tan(phi) - phi)

    def rot(x, y, ang):
        c, s = math.cos(ang), math.sin(ang)
        return x * c - y * s, x * s + y * c

    t = np.linspace(0, t_max, 60)
    x_inv = rb * (np.cos(t) + t * np.sin(t))
    y_inv = rb * (np.sin(t) - t * np.cos(t))
    xr, yr = rot(x_inv, y_inv, -beta_sym)
    xl, yl = rot(x_inv, -y_inv, +beta_sym)

    fig, ax = plt.subplots(figsize=(6.2, 4.8), dpi=160)

    # 單齒漸開線與基圓內徑向直線
    ax.plot(xr, yr, color="#1f77b4", lw=2.2, label="漸開線齒廓")
    ax.plot(xl, yl, color="#1f77b4", lw=2.2)
    ax.plot([rf * math.cos(-beta_sym), rb * math.cos(-beta_sym)],
            [rf * math.sin(-beta_sym), rb * math.sin(-beta_sym)],
            color="#d62728", lw=2.2, label="基圓內徑向直線 (rf < rb)")
    ax.plot([rf * math.cos(beta_sym), rb * math.cos(beta_sym)],
            [rf * math.sin(beta_sym), rb * math.sin(beta_sym)],
            color="#d62728", lw=2.2)

    a_r, a_l = math.atan2(yr[-1], xr[-1]), math.atan2(yl[-1], xl[-1])
    th_t = np.linspace(a_r, a_l, 25)
    ax.plot(ra * np.cos(th_t), ra * np.sin(th_t), color="#1f77b4", lw=2.2)

    # 四條參考圓弧
    th = np.linspace(-0.28, 0.28, 100)
    ax.plot(ra * np.cos(th), ra * np.sin(th), ":", color="#555555", lw=1.0, label=f"齒頂圓 ra={ra:.2f} mm")
    ax.plot(rp * np.cos(th), rp * np.sin(th), "--", color="#2ca02c", lw=1.2, label=f"節圓 rp={rp:.2f} mm")
    ax.plot(rb * np.cos(th), rb * np.sin(th), "-.", color="#ff7f0e", lw=1.3, label=f"基圓 rb={rb:.3f} mm")
    ax.plot(rf * np.cos(th), rf * np.sin(th), ":", color="#d62728", lw=1.0, label=f"齒根圓 rf={rf:.3f} mm")

    ax.set_aspect("equal")
    ax.set_xlim(3.65, 5.25)
    ax.set_ylim(-0.95, 0.95)
    ax.set_title("第二級行星輪 3b (N=18) 單齒漸開線輪廓", fontsize=11, fontweight="bold")
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.legend(loc="lower right", fontsize=8.2)
    ax.grid(True, linestyle=":", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_involute_profile_N18.png"), dpi=160)
    plt.close()


def draw_motion_theory():
    t = np.linspace(0, 3.0, 100)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.0), dpi=160)

    # 左圖：僅保留題目要求的輸入、輸出、行星輪角速度
    ax1.plot(t, np.full_like(t, 360.0), color="#d62728", lw=2.0, label="輸入：分針軸 1a (360°/s)")
    ax1.plot(t, np.full_like(t, 30.0), color="#1f77b4", lw=2.0, label="輸出：時針管 Cb (30°/s)")
    ax1.plot(t, np.full_like(t, -90.0), color="#2ca02c", lw=2.0, label="行星輪 3b (-90°/s)")
    ax1.axhline(0, color="#666666", lw=0.8)
    ax1.set_title("各構件角速度", fontsize=11, fontweight="bold")
    ax1.set_xlabel("時間 (s)")
    ax1.set_ylabel("角速度 (deg/s)")
    ax1.set_xlim(0, 3.0)
    ax1.set_ylim(-140, 410)
    ax1.legend(loc="center right", fontsize=8.5)
    ax1.grid(True, linestyle=":", alpha=0.4)

    # 右圖：分針與時針累計轉角
    ax2.plot(t, 360.0 * t, color="#d62728", lw=2.0, label="分針轉角 (3秒 = 1080°)")
    ax2.plot(t, 30.0 * t, color="#1f77b4", lw=2.0, label="時針轉角 (3秒 = 90°)")
    ax2.scatter([3.0, 3.0], [1080.0, 90.0], color=["#d62728", "#1f77b4"], s=35, zorder=5)
    ax2.set_title("12:00 至 3:00 轉角驗證", fontsize=11, fontweight="bold")
    ax2.set_xlabel("時間 (s)")
    ax2.set_ylabel("轉角 (deg)")
    ax2.set_xlim(0, 3.1)
    ax2.set_ylim(-30, 1160)
    ax2.legend(loc="upper left", fontsize=8.5)
    ax2.grid(True, linestyle=":", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_clock_motion_theory.png"), dpi=160)
    plt.close()


if __name__ == "__main__":
    draw_kinematic_schematic()
    draw_involute_profile()
    draw_motion_theory()
    print("已更新精簡版 fig1, fig2, fig3！")
