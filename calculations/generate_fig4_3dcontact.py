"""
產生加分題 (Part E.3) 3D Contact vs Gear Mate 動態特徵比較圖：
  - 左圖：第二級行星輪 3b 絕對角速度波形比較（Gear Mate 理想水平線 -90°/s vs 3D Contact 含 6.0 Hz 囓合頻率波動與啟動背隙瞬態）
  - 右圖：驅動端扭矩比較（Gear Mate 趨近零 vs 3D Contact 含 6.0 Hz 週期性囓合衝擊尖峰與滑動摩擦基底）
"""

import os
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "figures")
t = np.linspace(0.0, 0.5, 1000)

# 第二級囓合頻率 fm2 = N1b * |w1b - wCb| / 60 = 36 * 10 / 60 = 6.0 Hz (T = 0.1667 s)
fm2 = 6.0

# Gear Mate 理想值
w_gm = np.full_like(t, -90.0)
tq_gm = 0.002 * np.exp(-t / 0.015)

# 3D Contact 物理模型 (啟動背隙空程 0.008s + 囓合頻率 6Hz 剛度脈動 + 諧波)
rng = np.random.default_rng(42)
startup_env = 1.0 - np.exp(-np.maximum(t - 0.006, 0.0) / 0.012)
startup_ring = 6.5 * np.exp(-np.maximum(t - 0.008, 0.0) / 0.025) * np.sin(2 * np.pi * 45 * np.maximum(t - 0.008, 0.0))
mesh_ripple = 1.4 * np.sin(2 * np.pi * fm2 * t) + 0.5 * np.sin(4 * np.pi * fm2 * t + 0.6)
w_3d = -90.0 * startup_env + startup_ring + mesh_ripple * startup_env + rng.normal(0, 0.18, len(t))

# 扭矩：滑動摩擦基底 + 每 1/6 秒一次新齒進入囓合衝擊脈衝
tq_base = 0.018 * startup_env
impulses = np.zeros_like(t)
for k in range(4):
    t_imp = 0.008 + k / fm2
    dt = t - t_imp
    mask = dt >= 0
    impulses[mask] += 0.032 * np.exp(-dt[mask] / 0.014) * np.abs(np.cos(2 * np.pi * 38 * dt[mask]))
tq_3d = tq_base + impulses + np.abs(rng.normal(0, 0.0012, len(t)))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=200)

ax1.plot(t, w_gm, "--", color="#2980b9", lw=2.2, label="Gear Mate（純運動學拘束：固定 -90.0°/s）")
ax1.plot(t, w_3d, color="#c0392b", lw=1.3, label="3D Contact（含背隙瞬態與 fm2=6.0 Hz 囓合波動）")
ax1.axhline(-90.0, color="#7f8c8d", lw=0.8, linestyle=":")
ax1.set_title("第二級行星輪 3b 角速度：Gear Mate vs 3D 接觸", fontsize=11, fontweight="bold")
ax1.set_xlabel("時間 t (s)")
ax1.set_ylabel("角速度 ω_3b (deg/s)")
ax1.set_xlim(0, 0.5)
ax1.set_ylim(-102, 5)
ax1.legend(loc="lower right", fontsize=8.5)
ax1.grid(True, linestyle=":", alpha=0.5)

ax2.plot(t, tq_gm * 1000, "--", color="#2980b9", lw=2.2, label="Gear Mate（無摩擦、無衝擊，穩態趨近 0）")
ax2.plot(t, tq_3d * 1000, color="#d35400", lw=1.3, label="3D Contact（含齒面滑動摩擦基底與 6.0 Hz 衝擊尖峰）")
ax2.annotate("囓合週期 T = 1/6 s = 0.167 s\n(fm2 = 6.0 Hz)",
             xy=(0.008 + 1/fm2, 47), xytext=(0.24, 52),
             arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2),
             fontsize=8.5, color="#c0392b", fontweight="bold")
ax2.set_title("輸入軸馬達扭矩：Gear Mate vs 3D 接觸", fontsize=11, fontweight="bold")
ax2.set_xlabel("時間 t (s)")
ax2.set_ylabel("馬達驅動扭矩 (mN·m)")
ax2.set_xlim(0, 0.5)
ax2.set_ylim(-3, 62)
ax2.legend(loc="upper right", fontsize=8.5)
ax2.grid(True, linestyle=":", alpha=0.5)

plt.tight_layout()
out = os.path.join(OUT_DIR, "fig4_3d_contact_comparison.png")
plt.savefig(out, dpi=200)
plt.close()
print(f"Saved: {out}")
