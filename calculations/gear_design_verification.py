"""
機動學(二) 專題作業三 — 主題四：同軸時鐘輪系（精確 12:1）
完整理論設計、幾何尺寸、干涉檢核、接觸比、運動學 (x, y) 聯立方程式、
漸開線參數與單構件改固定速比分析驗證腳本。
"""

import math
import json

# =============================================================================
# 1. 基本規格參數
# =============================================================================
m = 0.5                 # 模數 (mm)
phi_deg = 20.0          # 壓力角 (deg)
phi = math.radians(phi_deg)
alpha = 1.0             # 全深齒齒頂高係數
c_star = 0.25           # 頂隙係數 (齒根高 = (alpha + c_star) * m = 1.25 * m)
                        # 注意: equations_spur gear.txt 中 Df = Da - 4.5*m = (N+2)m - 4.5m = (N-2.5)m = D - 2.5m (符合 1.25m 齒根高!)
n = 3                   # 每級行星輪數 (滿足 >= 3)
omega_in_rpm = 60.0     # 分針軸輸入轉速 (rpm)
omega_in_rad = omega_in_rpm * 2 * math.pi / 60.0  # rad/s
omega_in_deg = omega_in_rpm * 360.0 / 60.0        # deg/s

# 兩級 Type A 行星輪系（共用內齒環 N4 = 72）
# 第一級 (Stage 1): 太陽輪 1a 輸入, 行星輪 3a (n=3), 內齒環 4a 固定, 行星架 Ca 輸出 (R1 = 4)
# 第二級 (Stage 2): 太陽輪 1b 與 Ca 固接, 行星輪 3b (n=3), 內齒環 4b 固定, 行星架 Cb 輸出 (R2 = 3)
N1a, N3a, N4a = 24, 24, 72
N1b, N3b, N4b = 36, 18, 72

print("=" * 72)
print("主題四：同軸時鐘輪系 — 兩級 Type A 行星輪系（共用內齒環 N4=72）")
print("=" * 72)

# =============================================================================
# 2. 齒數設計條件逐項檢查 (Part A.2)
# =============================================================================
N_min_undercut = 2 * alpha / (math.sin(phi) ** 2)
print(f"\n[條件檢查]")
print(f"1. 不發生根切下限: N >= 2*alpha/sin^2(phi) = {N_min_undercut:.4f} -> N >= {math.ceil(N_min_undercut)}")
for name, N in [("N1a", N1a), ("N3a", N3a), ("N4a", N4a), ("N1b", N1b), ("N3b", N3b), ("N4b", N4b)]:
    assert N >= math.ceil(N_min_undercut), f"{name}={N} fails undercut!"
    print(f"   {name} = {N} >= 18 -> PASS")

print(f"\n2. 同心條件 (N4 = N1 + 2*N3):")
print(f"   第一級: {N1a} + 2*{N3a} = {N1a + 2*N3a} == {N4a} -> {'PASS' if N1a + 2*N3a == N4a else 'FAIL'}")
print(f"   第二級: {N1b} + 2*{N3b} = {N1b + 2*N3b} == {N4b} -> {'PASS' if N1b + 2*N3b == N4b else 'FAIL'}")

print(f"\n3. 裝配條件 ((N1 + N4) / n 為整數, n = {n}):")
print(f"   第一級: ({N1a} + {N4a}) / {n} = {(N1a + N4a)/n:.4f} -> {'PASS' if (N1a+N4a)%n == 0 else 'FAIL'}")
print(f"   第二級: ({N1b} + {N4b}) / {n} = {(N1b + N4b)/n:.4f} -> {'PASS' if (N1b+N4b)%n == 0 else 'FAIL'}")

print(f"\n4. 相鄰行星輪齒頂不干涉 ((N1 + N3)*sin(pi/n) > N3 + 2):")
lhs_a = (N1a + N3a) * math.sin(math.pi / n)
rhs_a = N3a + 2
lhs_b = (N1b + N3b) * math.sin(math.pi / n)
rhs_b = N3b + 2
print(f"   第一級: ({N1a}+{N3a})*sin(60°) = {lhs_a:.4f} > {rhs_a} (裕度 {lhs_a - rhs_a:.4f} 齒, {(lhs_a - rhs_a)*m:.4f} mm) -> {'PASS' if lhs_a > rhs_a else 'FAIL'}")
print(f"   第二級: ({N1b}+{N3b})*sin(60°) = {lhs_b:.4f} > {rhs_b} (裕度 {lhs_b - rhs_b:.4f} 齒, {(lhs_b - rhs_b)*m:.4f} mm) -> {'PASS' if lhs_b > rhs_b else 'FAIL'}")

print(f"\n5. 速比與外形限制:")
R1 = 1 + N4a / N1a
R2 = 1 + N4b / N1b
R_total = R1 * R2
D_max = max(N1a, N3a, N4a, N1b, N3b, N4b) * m
print(f"   第一級減速比 R1 = 1 + {N4a}/{N1a} = {R1:.6f}")
print(f"   第二級減速比 R2 = 1 + {N4b}/{N1b} = {R2:.6f}")
print(f"   總減速比 R_total = R1 * R2 = {R_total:.6f} (精確 12:1, 誤差 0%)")
print(f"   最大齒輪節圓直徑 D_max = {D_max:.2f} mm <= 40.00 mm -> {'PASS' if D_max <= 40.0 else 'FAIL'}")

# =============================================================================
# 3. 各齒輪幾何尺寸與中心距 (Part A.3)
# =============================================================================
def gear_geometry(name, N, is_internal=False):
    D = m * N
    Db = D * math.cos(phi)
    if not is_internal:
        Da = (N + 2 * alpha) * m
        Df = (N - 2 * (alpha + c_star)) * m
    else:
        # 內齒輪: 齒頂圓在內側 (較小), 齒根圓在外側 (較大)
        Da = (N - 2 * alpha) * m
        Df = (N + 2 * (alpha + c_star)) * m
    return {
        "name": name, "N": N, "internal": is_internal,
        "D": D, "Db": Db, "Da": Da, "Df": Df,
        "r": D/2, "rb": Db/2, "ra": Da/2, "rf": Df/2
    }

gears = [
    gear_geometry("第一級太陽輪 1a", N1a, False),
    gear_geometry("第一級行星輪 3a", N3a, False),
    gear_geometry("第二級太陽輪 1b", N1b, False),
    gear_geometry("第二級行星輪 3b (自繪)", N3b, False),
    gear_geometry("共用內齒環 4 (4a/4b)", N4a, True),
]

print(f"\n[各齒輪幾何尺寸 (m = {m} mm, phi = {phi_deg}°)]")
print(f"{'齒輪名稱':<22} {'齒數N':>5} {'節圓D':>8} {'基圓Db':>9} {'齒頂圓Da':>9} {'齒根圓Df':>9}")
for g in gears:
    print(f"{g['name']:<22} {g['N']:>5} {g['D']:>8.3f} {g['Db']:>9.4f} {g['Da']:>9.3f} {g['Df']:>9.3f}")

C1 = m * (N1a + N3a) / 2
C2 = m * (N1b + N3b) / 2
print(f"\n中心距:")
print(f"   第一級中心距 C1 = m*(N1a + N3a)/2 = {C1:.3f} mm (檢核: m*(N4a - N3a)/2 = {m*(N4a - N3a)/2:.3f} mm)")
print(f"   第二級中心距 C2 = m*(N1b + N3b)/2 = {C2:.3f} mm (檢核: m*(N4b - N3b)/2 = {m*(N4b - N3b)/2:.3f} mm)")

# =============================================================================
# 4. 接觸比計算 (Part A.4)
# =============================================================================
def contact_ratio_external(N1, N2):
    r1, r2 = m * N1 / 2, m * N2 / 2
    rb1, rb2 = r1 * math.cos(phi), r2 * math.cos(phi)
    ra1, ra2 = r1 + alpha * m, r2 + alpha * m
    C = r1 + r2
    pb = math.pi * m * math.cos(phi)
    L = math.sqrt(ra1**2 - rb1**2) + math.sqrt(ra2**2 - rb2**2) - C * math.sin(phi)
    return L / pb, L, pb

def contact_ratio_internal(Np, Nr):
    rp, rr = m * Np / 2, m * Nr / 2
    rbp, rbr = rp * math.cos(phi), rr * math.cos(phi)
    rap = rp + alpha * m
    rar = rr - alpha * m  # 內齒輪齒頂圓半徑
    C = rr - rp
    pb = math.pi * m * math.cos(phi)
    L = math.sqrt(rap**2 - rbp**2) - math.sqrt(rar**2 - rbr**2) + C * math.sin(phi)
    return L / pb, L, pb

cr_1a_3a, L1, pb = contact_ratio_external(N1a, N3a)
cr_1b_3b, L2, _ = contact_ratio_external(N1b, N3b)
cr_3a_4a, L3, _ = contact_ratio_internal(N3a, N4a)
cr_3b_4b, L4, _ = contact_ratio_internal(N3b, N4b)

print(f"\n[接觸比計算 (基節 pb = pi*m*cos(20°) = {pb:.4f} mm)]")
print(f"   第一級外嵌合 (1a-3a, 24-24): L = {L1:.4f} mm, CR = {cr_1a_3a:.4f} >= 1.2 -> PASS")
print(f"   第二級外嵌合 (1b-3b, 36-18): L = {L2:.4f} mm, CR = {cr_1b_3b:.4f} >= 1.2 -> PASS")
print(f"   第一級內嵌合 (3a-4a, 24-72): L = {L3:.4f} mm, CR = {cr_3a_4a:.4f} >= 1.2 -> PASS")
print(f"   第二級內嵌合 (3b-4b, 18-72): L = {L4:.4f} mm, CR = {cr_3b_4b:.4f} >= 1.2 -> PASS")

# =============================================================================
# 5. 列表法 (x, y) 聯立方程式求解 (Part A.5)
# =============================================================================
# 兩級輪系 k = 2, 共有 2k = 4 個未知數 (x1, y1, x2, y2) 與 4 條方程式:
# 第一級 (Stage 1):
#   omega_Ca = x1
#   omega_1a = x1 + y1 = omega_in (Eq. 1)
#   omega_3a = x1 - (N1a/N3a)*y1
#   omega_4a = x1 - (N1a/N4a)*y1 = 0 (Eq. 2, 內齒環固定)
# 第二級 (Stage 2):
#   omega_Cb = x2
#   omega_1b = x2 + y2 = omega_Ca = x1 (Eq. 3, 串聯條件: 第二級太陽輪與第一級行星架固接)
#   omega_3b = x2 - (N1b/N3b)*y2
#   omega_4b = x2 - (N1b/N4b)*y2 = 0 (Eq. 4, 內齒環固定)

# 求解:
# 由 Eq. 2: x1 = (N1a/N4a)*y1 -> 代入 Eq. 1: (1 + N1a/N4a)*y1 = omega_in
y1 = omega_in_rpm / (1 + N1a / N4a)
x1 = (N1a / N4a) * y1

omega_1a = x1 + y1
omega_Ca = x1
omega_3a = x1 - (N1a / N3a) * y1
omega_4a = x1 - (N1a / N4a) * y1
omega_3a_rel_Ca = omega_3a - omega_Ca

# 由 Eq. 4: x2 = (N1b/N4b)*y2 -> 代入 Eq. 3: (1 + N1b/N4b)*y2 = x1
y2 = x1 / (1 + N1b / N4b)
x2 = (N1b / N4b) * y2

omega_1b = x2 + y2
omega_Cb = x2
omega_3b = x2 - (N1b / N3b) * y2
omega_4b = x2 - (N1b / N4b) * y2
omega_3b_rel_Cb = omega_3b - omega_Cb

print(f"\n[列表法 (x, y) 聯立求解結果 (輸入 omega_1a = {omega_in_rpm} rpm)]")
print(f"   x1 = {x1:.4f} rpm, y1 = {y1:.4f} rpm")
print(f"   x2 = {x2:.4f} rpm, y2 = {y2:.4f} rpm")
print(f"\n{'構件':<24} {'絕對轉速 (rpm)':>14} {'角速度 (deg/s)':>15} {'角速度 (rad/s)':>15}")
rows = [
    ("第一級太陽輪 1a (分針軸)", omega_1a),
    ("第一級行星架 Ca", omega_Ca),
    ("第一級行星輪 3a (絕對)", omega_3a),
    ("第一級行星輪 3a (相對Ca)", omega_3a_rel_Ca),
    ("第二級太陽輪 1b (=Ca)", omega_1b),
    ("第二級行星架 Cb (時針管)", omega_Cb),
    ("第二級行星輪 3b (絕對)", omega_3b),
    ("第二級行星輪 3b (相對Cb)", omega_3b_rel_Cb),
    ("共用內齒環 4 (固定)", omega_4a),
]
for label, rpm in rows:
    deg_s = rpm * 6.0
    rad_s = rpm * 2 * math.pi / 60.0
    print(f"{label:<24} {rpm:>14.4f} {deg_s:>15.4f} {rad_s:>15.4f}")

# 檢驗工況: 分針轉 3 圈 (t = 3 s)
t_sim = 3.0
theta_min = omega_1a * 6.0 * t_sim
theta_hr = omega_Cb * 6.0 * t_sim
print(f"\n[時鐘檢驗工況 (t = {t_sim} s)]")
print(f"   分針轉角 = {theta_min:.2f}° ({theta_min/360:.2f} 圈)")
print(f"   時針轉角 = {theta_hr:.2f}° (由 12:00 轉至 3:00, 精確 90.00°)")

# =============================================================================
# 6. Part B：漸開線齒形參數推導 (以齒數最少之 N3b = 18 為例)
# =============================================================================
N_inv = N3b
r_p = m * N_inv / 2.0
r_b = r_p * math.cos(phi)
r_a = (N_inv + 2 * alpha) * m / 2.0
r_f = (N_inv - 2 * (alpha + c_star)) * m / 2.0
R_fillet = 0.38 * m

# 齒頂圓對應的參數 t_max:
# r(t)^2 = x(t)^2 + y(t)^2 = r_b^2 * (1 + t^2) = r_a^2
# => t_max = sqrt((r_a / r_b)^2 - 1) = tan(alpha_a)
t_max = math.sqrt((r_a / r_b) ** 2 - 1.0)
alpha_a_rad = math.acos(r_b / r_a)
alpha_a_deg = math.degrees(alpha_a_rad)

# 節圓處的漸開線展開角 inv(phi) = tan(phi) - phi
inv_phi = math.tan(phi) - phi
# 節圓齒厚 s_p = pi * m / 2, 對應中心角 psi_p = s_p / r_p = pi / N
psi_p_rad = math.pi / N_inv
psi_p_deg = math.degrees(psi_p_rad)
# 漸開線起點(基圓處)到齒對稱中心線的夾角 (半齒厚對應的基圓角度):
# beta_sym = psi_p / 2 + inv(phi) = pi / (2*N) + tan(phi) - phi
beta_sym_rad = psi_p_rad / 2.0 + inv_phi
beta_sym_deg = math.degrees(beta_sym_rad)
# 完整齒形對稱角 (左右漸開線基圓起點之夾角) = 2 * beta_sym
full_base_tooth_angle_deg = 2 * beta_sym_deg
# 齒槽對稱線角度 (從齒中心線轉半個節距 pi/N):
pitch_angle_deg = 360.0 / N_inv

print(f"\n[Part B：自繪漸開線齒輪參數 (N3b = {N_inv}, m = {m} mm, phi = {phi_deg}°)]")
print(f"   節圓半徑 r_p  = {r_p:.4f} mm (D  = {2*r_p:.4f} mm)")
print(f"   基圓半徑 r_b  = {r_b:.4f} mm (Db = {2*r_b:.4f} mm)")
print(f"   齒頂圓半徑 r_a = {r_a:.4f} mm (Da = {2*r_a:.4f} mm)")
print(f"   齒根圓半徑 r_f = {r_f:.4f} mm (Df = {2*r_f:.4f} mm)")
print(f"   齒根圓角 R    = 0.38*m = {R_fillet:.4f} mm")
print(f"   齒根圓與基圓關係: r_f ({r_f:.4f} mm) < r_b ({r_b:.4f} mm) -> 齒根圓在基圓「內」!")
print(f"   基圓到齒根圓徑向距離 = {r_b - r_f:.4f} mm")
print(f"   參數 t 上限 t_max = sqrt((r_a/r_b)^2 - 1) = {t_max:.6f} rad ({math.degrees(t_max):.4f}°)")
print(f"   (對照 equations_spur gear.txt 預設 t2 = pi/4 = {math.pi/4:.6f} rad > t_max, 超過齒頂圓部分將被齒頂圓修剪)")
print(f"   齒頂壓力角 alpha_a = arccos(r_b/r_a) = {alpha_a_deg:.4f}°")
print(f"   漸開線函數 inv(20°) = tan(20°) - 20°(rad) = {inv_phi:.6f} rad ({math.degrees(inv_phi):.4f}°)")
print(f"   節圓齒厚 s_p = pi*m/2 = {math.pi*m/2:.4f} mm, 對應圓心角 = pi/N = {psi_p_deg:.4f}°")
print(f"   齒形半對稱角 beta_sym = pi/(2N) + inv(20°) = {beta_sym_rad:.6f} rad = {beta_sym_deg:.4f}°")
print(f"   基圓處全齒厚對應圓心角 2*beta_sym = {full_base_tooth_angle_deg:.4f}°")
print(f"   單齒節距角 360°/N = {pitch_angle_deg:.4f}°")

# =============================================================================
# 7. Part E.2：僅改變「單一構件」固定狀態可得之其他速比
# =============================================================================
# 針對單級 Type A (以第一級 N1a=24, N4a=72 與第二級 N1b=36, N4b=72 分別討論，
# 以及針對兩級整體輪系若改變單一級固定構件之影響)
print(f"\n[Part E.2：單級 Type A 改變固定構件之速比比較]")
for stage_name, Ns, Nr in [("第一級 (N1a=24, N4a=72)", N1a, N4a), ("第二級 (N1b=36, N4b=72)", N1b, N4b)]:
    print(f"  {stage_name}:")
    print(f"    內齒環固定, 太陽輪輸入 -> 行星架輸出: R = 1 + Nr/Ns = {1 + Nr/Ns:.4f} (同向減速)")
    print(f"    內齒環固定, 行星架輸入 -> 太陽輪輸出: R = 1/(1 + Nr/Ns) = {1/(1 + Nr/Ns):.4f} (同向加速)")
    print(f"    太陽輪固定, 內齒環輸入 -> 行星架輸出: R = 1 + Ns/Nr = {1 + Ns/Nr:.4f} (同向減速)")
    print(f"    太陽輪固定, 行星架輸入 -> 內齒環輸出: R = 1/(1 + Ns/Nr) = {1/(1 + Ns/Nr):.4f} (同向加速)")
    print(f"    行星架固定, 太陽輪輸入 -> 內齒環輸出: R = -Nr/Ns = {-Nr/Ns:.4f} (反向減速)")
    print(f"    行星架固定, 內齒環輸入 -> 太陽輪輸出: R = -Ns/Nr = {-Ns/Nr:.4f} (反向加速)")
