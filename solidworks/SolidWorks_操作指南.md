# SolidWorks 建模、組裝與 Motion 模擬操作指南（主題四：同軸時鐘輪系）

本指南對應本組最終設計：**兩級 Type A 行星輪系（共用固定內齒環 $N_4 = 72$，$m = 0.5\text{ mm}, \varphi = 20^\circ$）**。

---

## 第一階段：Part B 自繪漸開線齒輪（第二級行星輪 $3b$，$N = 18$）

1. 開啟新零件（單位設為 **MMGS**）。
2. 點選 `工具 (Tools)` $\rightarrow$ `數學關係式 (Equations)` $\rightarrow$ 點選 `匯入 (Import)`，選擇本專案資料夾中的 `solidworks/equations_N18_planet2.txt`（已預先填好 `a=20deg, M=0.5, T=18` 及 `D, Da, Df, Db, rb, S, R, tmax`）。
3. 在 **前基準面 (Front Plane)** 開啟草圖：
   - 以原點為圓心繪製四個建構線圓，分別標註直徑為 `="Da"` ($10\text{ mm}$)、`="D"` ($9\text{ mm}$)、`="Db"` ($8.4572\text{ mm}$)、`="Df"` ($7.75\text{ mm}$)。
4. 點選 `工具` $\rightarrow$ `草圖圖元` $\rightarrow$ `數學關係式驅動曲線 (Equation Driven Curve)`：
   - 選擇 **參數化 (Parametric)**：
     - $X_t$: `"rb"*cos(t)+"rb"*t*sin(t)`
     - $Y_t$: `"rb"*sin(t)-"rb"*t*cos(t)`
     - $t_1 = 0$，$t_2 = \text{pi}/4$（或 `="tmax"`，建議用 `pi/4` 讓曲線略超出齒頂圓再修剪）。
5. 定位齒形對稱中心線：
   - 繪製一條從原點出發的建構中心線，與漸開線和節圓 `D` 的交點重合。
   - 再從原點畫第二條建構中心線（作為齒中心對稱線），以「智慧型尺寸」標註兩線在節圓上的**弧長**為 `="S"/2`（$= 0.3927\text{ mm}$），或直接標註兩線夾角為 `5 deg`（$\frac{\pi}{2N} = 5^\circ$）。
6. 處理基圓內齒廓（因 $r_f = 3.875 < r_b = 4.2286$）：
   - 畫一條通過原點與漸開線起點（基圓上）的直線，延伸至齒根圓 `Df`。
7. 使用 `鏡射圖元 (Mirror Entities)`，將漸開線與基圓內徑向線以「齒中心對稱線」鏡射至另一側。
8. 將齒頂圓與齒根圓轉為實體或補畫圓弧，使用 `修剪圖元 (Trim)` 留出單一封閉齒輪廓，並在齒根兩角加上圓角 `="R"`（$0.19\text{ mm}$）。
9. 伸長填料（Extruded Boss）厚度 **`4.0 mm`**（兩側對稱或單向皆可），最後做**環狀複製排列（Circular Pattern）** `="T"`（18 齒），並於中心除料貫穿軸孔 $\varnothing 3.0\text{ mm}$。
10. 另存為 `Planet2_N18_Involute.SLDPRT`。

### B.4 與 Toolbox 齒輪疊合比對
- 開啟新組合件，插入 `Planet2_N18_Involute.SLDPRT` 與一顆 Toolbox ISO 正齒輪（`模數=0.5, 齒數=18, 壓力角=20°, 齒寬=4.0 mm`）。
- 將兩者設為**同心**與**前端面重合**，微調旋轉使單齒對齊，將其中一顆設為半透明異色，放大單齒截圖放入報告 B.4。

---

## 第二階段：Part C 建立 Toolbox 齒輪與自製構件

從右側「設計庫 (Design Library) $\rightarrow$ Toolbox $\rightarrow$ ISO $\rightarrow$ 動力傳動 $\rightarrow$ 齒輪」拖曳產生（建議右鍵「產生零件」或另存獨立零件檔以便 Pack and Go）：

| 齒輪 | Toolbox 類型 | 模數 | 齒數 | 壓力角 | 齒寬 | 軸孔直徑 | 存檔名稱 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 第一級太陽輪 & 行星輪 | 正齒輪 (Spur Gear) | 0.5 | 24 | 20° | 4 mm | 4.0 mm | `Sun1_Planet1_N24_TB.SLDPRT` |
| 第二級太陽輪 | 正齒輪 (Spur Gear) | 0.5 | 36 | 20° | 4 mm | 6.0 mm | `Sun2_N36_TB.SLDPRT` |
| 共用內齒環 | 內正齒輪 (Internal Spur Gear) | 0.5 | 72 | 20° | 12 mm | 外徑 44 mm | `Ring_N72_TB.SLDPRT` |

### 自製零件關鍵尺寸（確保軸向不干涉）
- **軸向配置參考（以 $Z = 0$ 為第一級中心面）**：
  - 共用內齒環 `Ring_N72`：$Z = -3\text{ mm}$ 至 $Z = +9\text{ mm}$（總寬 $12\text{ mm}$，完整包覆兩級）。
  - 第一級齒輪（$1a, 3a$）：$Z = -2\text{ mm}$ 至 $Z = +2\text{ mm}$（寬 $4\text{ mm}$）。
  - 第一級行星架 `Carrier1_Ca` 圓盤位於 $Z = +2.5\text{ mm}$ 至 $+3.5\text{ mm}$，銷軸（$\varnothing 4.0\text{ mm}$，分度圓 $\varnothing 24.0\text{ mm}$，3 支均布 $120^\circ$）向 $-Z$ 伸入 $3a$；中心軸套向 $+Z$ 伸出並與第二級太陽輪 $1b$ 固接。
  - 第二級齒輪（$1b, 3b$）：$Z = +4\text{ mm}$ 至 $Z = +8\text{ mm}$（寬 $4\text{ mm}$）。
  - 第二級行星架 `Carrier2_Cb` 圓盤位於 $Z = +8.5\text{ mm}$ 至 $+9.5\text{ mm}$，銷軸（$\varnothing 3.0\text{ mm}$，分度圓 $\varnothing 27.0\text{ mm}$，3 支均布 $120^\circ$）向 $-Z$ 伸入 $3b$；中心延伸中空時針管（外徑 $\varnothing 5.0\text{ mm}$、內孔 $\varnothing 3.2\text{ mm}$）至 $Z = +16\text{ mm}$ 並接上**時針**（長度 $12\text{ mm}$）。
  - 分針軸 `MinuteShaft_Hand`：$\varnothing 3.0\text{ mm}$ 圓軸（第一級段加粗至 $\varnothing 4.0\text{ mm}$ 固接太陽輪 $1a$），穿過 `Carrier1_Ca`、`Sun2` 與時針管中心孔，延伸至 $Z = +19\text{ mm}$ 接上**分針**（長度 $17\text{ mm}$）。

---

## 第三階段：組合件結合與干涉檢查

1. 插入 `Ring_N72` 作為第一個固定零件（Fixed），固定 `ClockDial_Housing`。
2. 依序加入各齒輪與行星架，完成所有**同心（Concentric）**與**軸向距離／重合**結合。
3. 鎖定固接組：
   - `MinuteShaft_Hand` 與 `Sun1`（鎖定同心旋轉，並讓分針於初始狀態指向 12:00 / $+Y$ 方向）。
   - `Carrier1_Ca` 與 `Sun2`（鎖定同心旋轉）。
   - `Carrier2_Cb` 時針於初始狀態亦指向 12:00（$+Y$ 方向）。
4. **手動對齒**：逐一旋轉行星輪 $3a$、$3b$ 使齒頂位於配對齒槽中央。
5. 加入 **機械結合 $\rightarrow$ 齒輪（Gear Mate）**：
   - `Sun1 (24)` ↔ `Planet1 (24)`（3 組）：比例 `24 : 24`，**不反轉**。
   - `Planet1 (24)` ↔ `Ring (72)`（1 組）：比例 `24 : 72`，**勾選反轉**。
   - `Sun2 (36)` ↔ `Planet2 (18)`（3 組）：比例 `36 : 18`，**不反轉**。
   - `Planet2 (18)` ↔ `Ring (72)`（1 組）：比例 `18 : 72`，**勾選反轉**。
6. 執行 `評估` $\rightarrow$ `干涉檢查`，分別於分針 $0^\circ, 120^\circ, 240^\circ$ 截圖確認「無干涉」。

---

## 第四階段：SolidWorks Motion 模擬與加分題

1. 於上方選單 `SolidWorks 外掛程式` 勾選開啟 **SolidWorks Motion**。
2. 切換至底部 `動作研究 1 (Motion Study 1)`，將左上角下拉選單從「動畫」改為 **「Motion 分析 (Motion Analysis)」**。
3. 點選 `馬達 (Motor)` $\rightarrow$ 選擇 `MinuteShaft_Hand` 圓柱面 $\rightarrow$ 旋轉馬達 $\rightarrow$ 等速 **`60 RPM`**（確認箭頭為順時針，從錶盤正面看）。
4. 將時間軸終點拖曳至 **`3.0 s`**，點選齒輪圖示（動作研究屬性），將幀數/秒設為 `60`。
5. 點選 **計算 (Calculate)**。確認 $t = 3.0\text{ s}$ 時，分針轉滿 3 圈回到 12，時針精確指向 3:00（$90^\circ$）。
6. 點選 `結果與繪圖 (Results and Plots)`，分別輸出以下 CSV 與圖表截圖：
   - 類別：`位移/速度/加速度` $\rightarrow$ `角速度` $\rightarrow$ `Z 分量`（沿旋轉軸分量）：
     1. `MinuteShaft_Hand`（理論 $+360^\circ/\text{s}$）
     2. `Carrier2_Cb`（理論 $+30^\circ/\text{s}$）
     3. `Planet1_N24`（理論 $-180^\circ/\text{s}$）與 `Planet2_N18`（理論 $-90^\circ/\text{s}$）
   - 類別：`位移/速度/加速度` $\rightarrow$ `角位移`：驗證 `Carrier2_Cb` 於 $3.0\text{ s}$ 時轉角為 $90.0^\circ$。
7. 點選 `儲存動畫 (Save Animation)` 匯出 **MP4**（長度建議設為 6–9 秒，30 fps）。
8. **加分題（3D 接觸）**：
   - 右鍵複製 `Motion Study 1` 命名為 `Motion_3D_Contact`。
   - 抑制第二級 `Sun2` 與 3 顆 `Planet2` 之間的 3 組外嵌合 Gear Mate。
   - 點選 `接觸 (Contact)` $\rightarrow$ 實體接觸 $\rightarrow$ 選取 `Sun2` 與 3 顆 `Planet2` $\rightarrow$ 材質選 `鋼 (乾燥)`。
   - 動作研究屬性設幀率 `200 fps`、勾選 `使用精確接觸`，模擬時間改為 `0.5 s`（節省計算時間），計算後輸出 `Planet2` 角速度與馬達扭矩圖表，與 Gear Mate 結果比較並截圖。
9. **打包繳交**：點選 `檔案 (File)` $\rightarrow$ `Pack and Go`，將所有零件、組合件與 Motion 研究打包，並與書面報告 PDF 及 MP4 動畫一同壓縮為 `組別_主題四.zip`。
