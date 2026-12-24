# 第 X 章動態圖表操作說明與視覺化設計理論（範本）

> **使用方式**：請將本範本複製至所屬章節目錄 `visualizations/<chapter>/CHART_GUIDE.md`（例如 `visualizations/ch3/CHART_GUIDE.md`、`visualizations/ch4/CHART_GUIDE.md`），並依本章完成的所有圖表逐一填寫，隨同圖表 PR 一併提交。

> 對應章節：《國家氣候變遷科學報告 2024》第 X 章〈章節名稱〉（`ch3` / `ch4`）  
> 涵蓋圖表：`chart_id_1`、`chart_id_2`、…

---

## 1. 本章視覺化共通設計規範

請簡述本章圖表沿用之全站視覺規範（配色、字體、高度與響應式設計、觀測／推估區隔原則），以及本章因應資料特性（如第三章 SSP 情境多曲線／不確定性區間、第四章跨領域風險矩陣）所做的特殊設計約定：

| 設計面向 | 本章實作規範 | 對應視覺化理論依據 |
| --- | --- | --- |
| **資訊探索架構** | 例如：總覽 → 情境／領域切換 → Hover Tooltip 詳情 | Shneiderman (1996) Visual Information-Seeking Mantra |
| **主要視覺編碼** | 例如：位置／長度編碼量化值、色相區分 SSP1-2.6 / SSP2-4.5 / SSP5-8.5 | Cleveland & McGill (1984) / Munzner (2014) Effectiveness Ranking |
| **不確定性／顯著性呈現** | 例如：信賴區間色帶、誤差棒或實心／空心標記 | Uncertainty Visualization / Tufte Graphical Integrity |
| **動態過場設計** | 例如：切換情境時固定座標軸並使用 `d3.transition()` | Heer & Robertson (2007) Animated Transitions |

---

## 2. 逐圖操作說明與設計理論詳解

*(請為本章每張圖表複製以下區塊並完整填寫；完整範例可參考 `visualizations/ch2/CHART_GUIDE.md`。)*

### 圖表一：`<chart_id>` — `<圖表標題>`

- **檔案位置**：`visualizations/<chapter>/<chart_id>/`（格式：`d3-html` 或 `plotly-json`；高度 `XXXpx`）
- **對應知識庫**：`knowledge/<chapter>/<doc_name>.md`
- **資料來源**：《國家氣候變遷科學報告 2024》第 X 章表／圖 X.X.X（p.XXX；基準期與排放情境說明）

#### 操作說明
1. **分頁／指標／情境切換**：說明每顆按鈕或下拉選單的用途與預設狀態。
2. **排序／篩選／播放互動**：說明進階互動操作與預期畫面變化。
3. **Hover／點擊聯動**：說明滑鼠懸停或點擊後會高亮的元素與 Tooltip 顯示欄位。

#### 視覺化設計與理論依據
- **圖表類型選擇（What–Why–How, Munzner）**：說明資料型態（定量／類別／時序／空間）、分析任務（比較／趨勢／分布／關聯）與所選視覺編碼如何精準對應。
- **知覺與色彩原則（Cleveland & McGill / Ware / Brewer）**：說明為何採用此座標軸配置、色票與雙重編碼（形狀／線型／文字標註）。
- **圖表誠信與不確定性（Tufte）**：說明如何標註基準期、推估區間、歷史觀測與未來推估分界，以及任何資料勘誤或限制。
- **設計取捨（為何不選其他圖表？）**：簡要說明為何排除其他常見但較不適宜的圖表（如圓餅圖、雙 Y 軸、堆疊長條圖等）。

---

## 3. 跨圖表展示與解說動線建議

說明本章多張圖表在期末展示或 RAG 問答中的建議閱讀順序，以及如何與其他章節（例如第二章歷史觀測 → 第三章未來推估 → 第四章領域衝擊）相互呼應。
