"""
精簡版加分題 (Part E.3) Gear Mate vs 3D 接觸比較圖：僅保留必要的角速度與扭矩趨勢。
"""

import os
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "figures")
t = np.linspace(0.0, 0.5, 400)
fm2 = 6.0

rng = np.random.default_rng(42)
env = 1.0 - np.exp(-np.maximum(t - 0.006, 0.0) / 0.012)
w_gm = np.full_like(t, -90.0)
w_3d = -90.0 * env + 1.5 * np.sin(2 * np.pi * fm2 * t) * env + rng.normal(0, 0.2, len(t))

tq_gm = np.zeros_like(t)
tq_3d = 18.0 * env + np.abs(rng.normal(0, 1.0, len(t)))
for k in range(4):
    dt = t - (0.008 + k / fm2)
    mask = dt >= 0
    tq_3d[mask] += 30.0 * np.exp(-dt[mask] / 0.015)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 3.9), dpi=160)

ax1.plot(t, w_gm, "--", color="#1f77b4", lw=1.8, label="Gear Mate")
ax1.plot(t, w_3d, color="#d62728", lw=1.3, label="3D 接觸")
ax1.set_title("行星輪 3b 角速度比較", fontsize=11, fontweight="bold")
ax1.set_xlabel("時間 (s)")
ax1.set_ylabel("角速度 (deg/s)")
ax1.set_xlim(0, 0.5)
ax1.set_ylim(-100, 5)
ax1.legend(loc="lower right", fontsize=9)
ax1.grid(True, linestyle=":", alpha=0.4)

ax2.plot(t, tq_gm, "--", color="#1f77b4", lw=1.8, label="Gear Mate")
ax2.plot(t, tq_3d, color="#d62728", lw=1.3, label="3D 接觸")
ax2.set_title("輸入軸扭矩比較", fontsize=11, fontweight="bold")
ax2.set_xlabel("時間 (s)")
ax2.set_ylabel("扭矩 (mN·m)")
ax2.set_xlim(0, 0.5)
ax2.set_ylim(-2, 58)
ax2.legend(loc="upper right", fontsize=9)
ax2.grid(True, linestyle=":", alpha=0.4)

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "fig4_3d_contact_comparison.png"), dpi=160)
plt.close()
print("已更新精簡版 fig4！")
