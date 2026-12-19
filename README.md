# 機動學（二）專題作業三：齒輪輪系的設計、建模與運動模擬

## 主題四：同軸時鐘輪系（精確 12 : 1）

本專案為成大（NCKU）機動學（二）專題作業三成果，設計並驗證一套**兩級 Type A 行星輪系串聯（共用固定內齒環 $N_4 = 72$）**之同軸同向時鐘減速機構，達成精確 $12 : 1$ 轉速比。

### 設計摘要

| 項目 | 規格 | 設計結果 |
| :--- | :--- | :--- |
| 模數 $m$ / 壓力角 $\varphi$ | $0.5\text{ mm}$ / $20^\circ$（全深齒） | $0.5\text{ mm}$ / $20^\circ$ |
| 第一級 Type A（$R_1 = 4$） | 行星輪數 $n \ge 3$ | $N_{1a}=24,\ N_{3a}=24,\ N_{4a}=72$（$n=3$） |
| 第二級 Type A（$R_2 = 3$） | 行星輪數 $n \ge 3$ | $N_{1b}=36,\ N_{3b}=18$（自繪漸開線）$,\ N_{4b}=72$（$n=3$） |
| 總減速比 | 精確 $12 : 1$，同軸同向 | $4 \times 3 = 12 : 1$（誤差 $0\%$） |
| 最大節圓直徑 | $\le 40\text{ mm}$ | $D_4 = 36.0\text{ mm}$ |
| 干涉檢查（$0^\circ / 120^\circ / 240^\circ / 1080^\circ$） | 至少 3 位置無干涉 | 全數 $0$ 干涉（$0.00000\text{ mm}^3$） |
| 檢驗工況（$60\text{ rpm}, 3.0\text{ s}$） | 12:00 $\to$ 3:00（$90^\circ$） | 分針 $1080^\circ$（3 圈）、時針精確 $90.00^\circ$ |

![輪系運動簡圖](figures/fig1_kinematic_schematic.png)

### 檔案結構

- `專題作業三_書面報告_主題四同軸時鐘輪系.docx` / `.pdf` / `.md`：完整書面報告（Part A–E ＋ 加分題 3D 接觸分析）
- `Clock_GearTrain_Motion.mp4`：30 fps 運動模擬動畫（12:00 $\to$ 3:00）
- `主題四_同軸時鐘輪系.zip`：期末完整繳交壓縮檔（含報告、動畫與 SolidWorks Pack and Go）
- `solidworks/`：
  - `parts/`：9 個 SolidWorks 零件檔（含自繪漸開線 `Planet2_N18_Involute.SLDPRT`、Toolbox 齒輪與自製行星架／軸／錶盤）
  - `assembly/`：`Clock_GearTrain_Assembly.SLDASM`（含同心結合與 8 組 Gear Mates）與 `Compare_B4_N18.SLDASM`
  - `equations_N18_planet2.txt`：漸開線齒輪數學關係式匯入檔
  - `SolidWorks_操作指南.md` 與自動化建構腳本
- `calculations/`：齒數搜尋驗證、接觸比、$(x, y)$ 聯立求解與圖表／報告生成腳本
- `figures/`：所有工程分析圖表與 SolidWorks 實機截圖
