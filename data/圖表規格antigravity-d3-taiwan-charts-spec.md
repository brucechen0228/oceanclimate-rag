# Antigravity 實作規格書：OceanClimate RAG 臺灣篇 D3.js 動態圖表與知識庫

本規格書供直接匯入 **Antigravity** 實作。請在 `oceanclimate-rag` 專案的 `feature/taiwan` 分支中，依據《國家氣候變遷科學報告 2024》第二章〈臺灣氣候變遷分析〉的真實觀測數據，建立 **4 組自包含 D3.js v7 互動視覺化圖表**與 **4 份對應的 RAG Markdown 知識文件**。

## 1. 全域實作規範（嚴格遵守）

### 1.1 檔案結構

請建立以下完整目錄與檔案（不可修改 `rag/`、`backend/`、`app.py`）：

```text
oceanclimate-rag/
├── knowledge/taiwan/
│   ├── sea_level_rise.md
│   ├── ocean_warming_acidification.md
│   ├── temperature_trends.md
│   └── season_shift.md
└── visualizations/taiwan/
    ├── taiwan_sea_level_vlm/
    │   ├── metadata.json
    │   ├── data.json
    │   └── index.html
    ├── taiwan_surrounding_seas/
    │   ├── metadata.json
    │   ├── data.json
    │   └── index.html
    ├── taiwan_station_temp_trends/
    │   ├── metadata.json
    │   ├── data.json
    │   └── index.html
    └── taiwan_season_shift/
        ├── metadata.json
        ├── data.json
        └── index.html
```

### 1.2 Streamlit iframe 與 D3.js 技術約束

1. **單檔自包含（極重要）**：`index.html` 將透過 Streamlit `components.html()` 在 `srcdoc` iframe 中渲染。**禁止**使用 `d3.json("./data.json")` 或 `d3.csv("./data.csv")` 讀取本地相對路徑（會因 `srcdoc` 無 origin 導致載入失敗）。請將完整數據以 `const DATA = ...;` 直接內嵌於 `index.html` 中，同時在同目錄保存一份相同的 `data.json` 供資料追溯與重現。
2. **D3.js 版本**：透過 `<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>` 載入 D3.js v7。若需繪製臺灣地圖，請將簡化的臺灣本島與澎湖、蘭嶼 GeoJSON 座標直接內嵌在 `index.html`（避免依賴外部 GeoJSON 網址導致斷線或 CORS 失敗）。
3. **響應式尺寸與無捲軸**：`body` 設 `margin: 0; padding: 12px; box-sizing: border-box; overflow: hidden;`；圖表寬度使用 `ResizeObserver` 或 SVG `viewBox` 自動填滿父容器（支援 680px–1100px 寬度），總高度嚴格控制在 `metadata.json` 指定的 `height` 內。
4. **視覺一致性與科學標註**：
   * 字體：`'Noto Sans TC', 'Microsoft JhengHei', -apple-system, BlinkMacSystemFont, sans-serif`。
   * 配色：採低飽和海洋科學專業配色（深海藍 `#0F4C81`、暖化紅 `#C0392B`、冷卻／上升青 `#16A085`、中性灰 `#64748B`、背景 `#FFFFFF` / 卡片 `#F8FAFC`）。
   * 每張圖表必須包含：**主標題、副標題（含觀測期間與基準期）、互動控制列、浮動 Tooltip、圖例（含統計顯著性或誤差棒說明）、底部資料來源註記**。
   * **禁止捏造或補插未提供的數值**，所有數字必須 100% 與下方數據表一致。

## 2. 圖表一：`taiwan_sea_level_vlm`（臺灣沿海海平面上升與地層變動）

### 2.1 `metadata.json`

```json
{
  "id": "taiwan_sea_level_vlm",
  "title": "臺灣沿海 19 個潮位站海平面上升與地層變動（1993–2015）",
  "country": "taiwan",
  "topics": ["sea_level_rise", "land_subsidence", "tide_gauge"],
  "format": "d3-html",
  "entrypoint": "index.html",
  "height": 600,
  "source": "國家氣候變遷科學報告 2024 第二章表 2.5.1（摘自 Lan et al., 2017, Table 1）",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "mm/yr",
  "draft": false
}
```

### 2.2 視覺化與 D3.js 互動設計

* **雙視圖聯動版面**：
  * 左側（約 40% 寬度）：臺灣本島與離島簡化輪廓地圖（`d3.geoMercator().fitSize(...)`），標出 19 個潮位站精確經緯度。
  * 右側（約 60% 寬度）：可排序的**發散棒棒糖圖（Diverging Lollipop Chart）＋誤差棒（Error Bars）**。
* **互動控制**：
  1. 指標切換按鈕（3 組）：
     * **絕對海平面趨勢（潮位站 TG vs. 衛星 Altimetry）**：顯示雙點與誤差棒，加上兩條垂直參考虛線——**全臺平均（2.2 mm/yr）與**全球平均（3.2 mm/yr, 1993–2012）。
     * **地層垂直變動（ALT-TG / GPS）**：正值（藍綠色＝地殼抬升）、負值（深橘紅＝地層下陷），醒目標註東石（-31.0）、箔子寮（-26.8）、塭港（-23.5）、後壁湖（-17.8）等嚴重下陷熱區。
     * **相對海平面風險視角（絕對海平面 − 地層變動）**：動態呈現當絕對海平面上升疊加地層下陷時，西南沿海實際面臨的相對水位上升速率（公式明確標註於副標題與 Tooltip，註明為依表 2.5.1 數值推算之示意比較）。
  2. 排序切換：「由北至南／環島順序」或「依數值高低排序」。
  3. **左右雙向 Hover 聯動**：滑鼠移至任一測站點或長條，同步高亮兩側對應站點並顯示完整 Tooltip（站名、觀測期間、TG、Altimetry、ALT-TG、GPS、相關係數 C.C.）。

### 2.3 精確數據（表 2.5.1，p.162，單位：mm/yr）

```json
{
  "reference": {
    "taiwan_tg_mean": 2.2,
    "taiwan_alt_mean": 2.2,
    "taiwan_alt_std": 0.3,
    "taiwan_vlm_alt_tg_mean": -6.5,
    "taiwan_vlm_gps_mean": -7.9,
    "global_mean_1993_2012": 3.2,
    "global_std_1993_2012": 0.1
  },
  "stations": [
    {"code": "KL", "name_zh": "基隆", "name_en": "Keelung", "period": "1993-2015", "lat": 25.155, "lon": 121.752, "tg": 2.7, "tg_std": 0.3, "tg_err": 0.6, "alt": 2.3, "alt_std": 0.3, "vlm_alt_tg": 1.5, "vlm_alt_tg_std": 0.5, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.73},
    {"code": "LD", "name_zh": "龍洞", "name_en": "Longdong", "period": "2001-2015", "lat": 25.098, "lon": 121.918, "tg": 1.6, "tg_std": 0.6, "tg_err": 1.1, "alt": 2.4, "alt_std": 0.3, "vlm_alt_tg": -2.5, "vlm_alt_tg_std": 0.9, "vlm_gps": -3.5, "vlm_gps_std": 0.1, "cc": 0.73},
    {"code": "GF", "name_zh": "梗枋", "name_en": "Gengfang", "period": "1993-2008", "lat": 24.892, "lon": 121.869, "tg": 3.5, "tg_std": 0.6, "tg_err": 0.9, "alt": 2.4, "alt_std": 0.3, "vlm_alt_tg": 4.2, "vlm_alt_tg_std": 0.7, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.62},
    {"code": "SA", "name_zh": "蘇澳", "name_en": "Su-ao", "period": "1997-2015", "lat": 24.593, "lon": 121.867, "tg": 1.1, "tg_std": 0.4, "tg_err": 0.6, "alt": 2.3, "alt_std": 0.3, "vlm_alt_tg": -5.2, "vlm_alt_tg_std": 0.5, "vlm_gps": -4.6, "vlm_gps_std": 0.1, "cc": 0.68},
    {"code": "HL", "name_zh": "花蓮", "name_en": "Hualien", "period": "1997-2015", "lat": 23.981, "lon": 121.624, "tg": -0.5, "tg_std": 0.5, "tg_err": 1.1, "alt": 1.9, "alt_std": 0.5, "vlm_alt_tg": -6.2, "vlm_alt_tg_std": 1.0, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.25},
    {"code": "CHG", "name_zh": "成功", "name_en": "Chenggong", "period": "1993-2015", "lat": 23.097, "lon": 121.380, "tg": 1.3, "tg_std": 0.4, "tg_err": 1.0, "alt": 2.0, "alt_std": 0.6, "vlm_alt_tg": -2.1, "vlm_alt_tg_std": 0.9, "vlm_gps": 1.5, "vlm_gps_std": 0.1, "cc": 0.20},
    {"code": "FG", "name_zh": "富岡", "name_en": "Fugang", "period": "1993-2015", "lat": 22.791, "lon": 121.192, "tg": 2.9, "tg_std": 0.4, "tg_err": 0.6, "alt": 2.2, "alt_std": 0.5, "vlm_alt_tg": 1.8, "vlm_alt_tg_std": 0.5, "vlm_gps": -1.2, "vlm_gps_std": 0.1, "cc": 0.57},
    {"code": "LY", "name_zh": "蘭嶼", "name_en": "Lanyu", "period": "2001-2015", "lat": 22.058, "lon": 121.507, "tg": 1.9, "tg_std": 1.1, "tg_err": 1.3, "alt": 3.0, "alt_std": 0.5, "vlm_alt_tg": -0.4, "vlm_alt_tg_std": 0.7, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.85},
    {"code": "HBH", "name_zh": "後壁湖", "name_en": "Houbihu", "period": "1998-2015", "lat": 21.946, "lon": 120.745, "tg": 1.6, "tg_std": 0.8, "tg_err": 1.5, "alt": 2.5, "alt_std": 0.5, "vlm_alt_tg": -17.8, "vlm_alt_tg_std": 1.3, "vlm_gps": -23.4, "vlm_gps_std": 0.3, "cc": 0.23},
    {"code": "SGZ", "name_zh": "蟳廣嘴", "name_en": "Syunguangzui", "period": "1993-2015", "lat": 21.986, "lon": 120.712, "tg": 2.4, "tg_std": 0.4, "tg_err": 0.7, "alt": 2.5, "alt_std": 0.4, "vlm_alt_tg": -10.3, "vlm_alt_tg_std": 0.6, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.49},
    {"code": "DG", "name_zh": "東港", "name_en": "Donggang", "period": "1998-2015", "lat": 22.465, "lon": 120.438, "tg": 2.8, "tg_std": 0.7, "tg_err": 1.0, "alt": 2.2, "alt_std": 0.4, "vlm_alt_tg": -5.7, "vlm_alt_tg_std": 0.7, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.73},
    {"code": "KS", "name_zh": "高雄", "name_en": "Kaohsiung", "period": "1993-2014", "lat": 22.614, "lon": 120.288, "tg": 2.7, "tg_std": 0.4, "tg_err": 0.6, "alt": 2.2, "alt_std": 0.4, "vlm_alt_tg": 0.6, "vlm_alt_tg_std": 0.4, "vlm_gps": -0.9, "vlm_gps_std": 0.1, "cc": 0.88},
    {"code": "JG", "name_zh": "將軍", "name_en": "Jiangjun", "period": "1993-2015", "lat": 23.213, "lon": 120.083, "tg": 2.5, "tg_std": 0.5, "tg_err": 0.7, "alt": 2.2, "alt_std": 0.4, "vlm_alt_tg": -3.1, "vlm_alt_tg_std": 0.5, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.69},
    {"code": "DS", "name_zh": "東石", "name_en": "Dongshi", "period": "1993-2015", "lat": 23.450, "lon": 120.139, "tg": 2.4, "tg_std": 0.5, "tg_err": 0.9, "alt": 2.3, "alt_std": 0.5, "vlm_alt_tg": -31.0, "vlm_alt_tg_std": 0.7, "vlm_gps": -32.4, "vlm_gps_std": 0.1, "cc": 0.43},
    {"code": "WG", "name_zh": "塭港", "name_en": "Wenggang", "period": "1993-2015", "lat": 23.467, "lon": 120.123, "tg": 1.8, "tg_std": 0.4, "tg_err": 1.0, "alt": 2.4, "alt_std": 0.5, "vlm_alt_tg": -23.5, "vlm_alt_tg_std": 0.9, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.43},
    {"code": "PH", "name_zh": "澎湖", "name_en": "Penghu", "period": "1993-2015", "lat": 23.560, "lon": 119.577, "tg": 2.2, "tg_std": 0.4, "tg_err": 0.6, "alt": 2.4, "alt_std": 0.4, "vlm_alt_tg": 5.6, "vlm_alt_tg_std": 0.4, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.70},
    {"code": "BZL", "name_zh": "箔子寮", "name_en": "Boziliao", "period": "1995-2015", "lat": 23.619, "lon": 120.138, "tg": 2.1, "tg_std": 0.6, "tg_err": 1.1, "alt": 2.5, "alt_std": 0.5, "vlm_alt_tg": -26.8, "vlm_alt_tg_std": 0.9, "vlm_gps": null, "vlm_gps_std": null, "cc": 0.37},
    {"code": "TCP", "name_zh": "臺中港", "name_en": "Taichung Port", "period": "1993-2015", "lat": 24.288, "lon": 120.533, "tg": 3.7, "tg_std": 0.5, "tg_err": 1.2, "alt": 3.2, "alt_std": 0.8, "vlm_alt_tg": -3.9, "vlm_alt_tg_std": 1.1, "vlm_gps": -3.3, "vlm_gps_std": 0.1, "cc": 0.44},
    {"code": "HSC", "name_zh": "新竹", "name_en": "Hsinchu", "period": "1993-2015", "lat": 24.849, "lon": 120.921, "tg": 2.8, "tg_std": 0.4, "tg_err": 1.2, "alt": 2.9, "alt_std": 0.8, "vlm_alt_tg": 1.0, "vlm_alt_tg_std": 1.1, "vlm_gps": -3.3, "vlm_gps_std": 0.1, "cc": 0.23}
  ]
}
```

## 3. 圖表二：`taiwan_surrounding_seas`（臺灣周邊海域暖化階段、海平面與酸化比較）

### 3.1 `metadata.json`

```json
{
  "id": "taiwan_surrounding_seas",
  "title": "臺灣周邊海域海溫變遷階段、海平面與海洋酸化對比",
  "country": "taiwan",
  "topics": ["ocean_warming", "sea_surface_temperature", "ocean_acidification", "sea_level_rise"],
  "format": "d3-html",
  "entrypoint": "index.html",
  "height": 560,
  "source": "國家氣候變遷科學報告 2024 第二章 2.5 節（p.159–169）",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "°C/decade, mm/yr, pH unit/yr",
  "draft": false
}
```

### 3.2 視覺化與 D3.js 互動設計

* **分頁切換設計（3 個互動視圖）**：
  1. **Tab 1 — 臺灣海峽百年海溫六階段斜率動畫（1870–2018）**：
     * 橫軸為年份（1870–2020），縱軸為階段斜率（`°C/decade`）與階段色塊。
     * 提供「播放演變（Play）」與單階段點擊按鈕，依序以 `d3.transition()` 繪出 6 個階段（負斜率藍、正斜率紅），高亮 1998–2012「全球暖化停滯（-0.52°C/10年）」與 2012–2018「再度加速（+0.63°C/10年）」，並在側欄或卡片顯示對應物理機制。
  2. **Tab 2 — 四大海域海溫與海平面對照條**：
     * 可切換「海溫增溫速率（°C/10年）」與「海平面上升速率（mm/yr）」，以水平長條＋誤差區間線對比臺灣海峽、東海、南海、西北太平洋邊緣與全球平均，清楚標示各文獻觀測期間（避免跨時期直接混淆）。
  3. **Tab 3 — 海洋酸化速率與碳酸鈣飽和度（$\Omega$）風險視圖**：
     * 對比臺灣附近海域（21°N–27°N, 118°E–124°E，-0.0017 pH/yr）與全球大洋範圍（-0.0016 至 -0.0018 pH/yr），下方以視覺區間條呈現歷史觀測與未來推估分界（預估邊緣海域 $\Omega$ 在未來 60–350 年下降至低於 1）。

### 3.3 精確數據（2.5 節，p.159–169）

```json
{
  "taiwan_strait_stages": [
    {"period": "1870–1920", "start": 1870, "end": 1920, "rate": -0.15, "label": "緩慢降溫", "note": "長期波動期（Lee et al., 2021 圖 2.5.1）"},
    {"period": "1920–1945", "start": 1920, "end": 1945, "rate": 0.40, "label": "顯著增溫", "note": "20 世紀前半段增溫（Lee et al., 2021 圖 2.5.1）"},
    {"period": "1945–1972", "start": 1945, "end": 1972, "rate": -0.15, "label": "微幅降溫", "note": "戰後中期降溫段（Lee et al., 2021 圖 2.5.1）"},
    {"period": "1972–1998", "start": 1972, "end": 1998, "rate": 0.61, "label": "快速增溫", "note": "伴隨強聖嬰事件與冬季海洋鋒面推移（Lee et al., 2021）"},
    {"period": "1998–2012", "start": 1998, "end": 2012, "rate": -0.52, "label": "暖化停滯（Hiatus）", "note": "與全球暖化停滯時期重疊（Lee et al., 2021）"},
    {"period": "2012–2018", "start": 2012, "end": 2018, "rate": 0.63, "label": "再度加速增溫", "note": "2012 年後停滯現象被快速增溫取代，冬季最顯著（Lee et al., 2021）"}
  ],
  "regional_sst": [
    {"region": "臺灣海峽（長期）", "period": "1957–2016", "rate_per_decade": 0.23, "err": null, "source": "詹森等人 (2018)", "note": "60 年累積增溫約 1.4°C，冬春季最顯著"},
    {"region": "東海", "period": "1982–2011", "rate_per_decade": 0.21, "err": 0.08, "source": "Wang et al. (2019)", "note": "NOAA OISST，長江口附近增溫最快，冬季較明顯"},
    {"region": "南海（停滯前）", "period": "1970–1998", "rate_per_decade": 0.15, "err": null, "source": "Jiang et al. (2021)", "note": "每年約 0.015°C；1999 年後因冬季季風增強而停滯"},
    {"region": "全球海溫平均", "period": "1981–2018", "rate_per_decade": 0.09, "err": null, "source": "Bulgin et al. (2020)", "note": "全球平均參考基準"}
  ],
  "regional_sea_level": [
    {"region": "臺灣沿海平均（潮位/衛星）", "period": "1993–2015", "rate_mm_yr": 2.2, "err": 0.3, "source": "Lan et al. (2017)", "note": "受 2013 年後 ENSO 與 PDO 影響短期略低於全球"},
    {"region": "東海與黑潮", "period": "1993–2010", "rate_mm_yr": 2.5, "err": 0.4, "source": "Xu et al. (2015)", "note": "期間累計上升 45.0 mm，黑潮主軸東側高於西側"},
    {"region": "西北太平洋邊緣（中位估計）", "period": "2013–2019", "rate_mm_yr": 2.99, "range": [2.55, 3.42], "source": "Yuan et al. (2021)", "note": "整體約 2.55–3.42 mm/yr，大陸沿岸最高可達 6 mm/yr"},
    {"region": "南海", "period": "1993–2016", "rate_mm_yr": 4.42, "err": 0.25, "source": "Fu et al. (2019)", "note": "4–9 月升幅較大，與 SOI/PDO 高度相關"},
    {"region": "全球平均", "period": "1993–2012", "rate_mm_yr": 3.2, "err": 0.1, "source": "Cazenave & Cozannet (2014)", "note": "全球平均參考基準"}
  ],
  "acidification": {
    "taiwan_region": "21°N–27°N, 118°E–124°E",
    "period": "1993–2020",
    "taiwan_rate_ph_yr": -0.0017,
    "global_rate_range_ph_yr": [-0.0018, -0.0016],
    "source_obs": "CMEMS Global Ocean Biogeochemistry Hindcast (GLOBAL_MULTIYEAR_BGC_001_029)",
    "projection_omega_lt_1_years": [60, 350],
    "projection_source": "Luo & Boudreau (2016)",
    "projection_note": "未來推估：南海、東海、日本海等邊緣海域碳酸鈣飽和度 Ω 可能在未來 60–350 年降至 1 以下"
  }
}
```

## 4. 圖表三：`taiwan_station_temp_trends`（臺灣六大百年測站氣溫趨勢與日夜溫差縮小）

### 4.1 `metadata.json`

```json
{
  "id": "taiwan_station_temp_trends",
  "title": "臺灣 6 個百年測站氣溫趨勢與日夜溫差縮小（1973–2022）",
  "country": "taiwan",
  "topics": ["temperature_trend", "diurnal_temperature_range", "urban_warming"],
  "format": "d3-html",
  "entrypoint": "index.html",
  "height": 560,
  "source": "國家氣候變遷科學報告 2024 第二章表 2.2.1–2.2.4（中央氣象署）",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "°C/decade",
  "draft": false
}
```

### 4.2 視覺化與 D3.js 互動設計

* **圖表類型**：**互動式分組啞鈴圖（Connected Dumbbell Plot）＋日夜溫差模式切換**。
  * 預設「最高溫 vs. 最低溫啞鈴模式」：每個測站一條水平軌道，以橘紅圓點表示**日最高溫趨勢**、深藍圓點表示**日最低溫趨勢**、紫色菱形標記**年平均溫趨勢**，中間連線著色強調兩者差距（最低溫 > 最高溫時代表日夜溫差縮小）。
  * 切換「日夜溫差發散長條模式」：以 0 為基準線呈現表 2.2.4 的日夜溫差變化（負值向左＝溫差縮小）。
* **互動控制**：
  1. 期間切換：**近 30 年（1993–2022）** vs. **近 50 年（1973–2022）**。
  2. 季節切換：**全年** / **夏半年（5–10 月）** / **冬半年（11–4 月）**。
  3. **統計顯著性視覺編碼**：`sig: true`（通過 5% Mann-Kendall 檢定）繪製為**實心填滿圓點**；`sig: false`（未通過）繪製為**白底彩色虛線外框空心圓**，並於圖例明確說明。

### 4.3 精確數據（表 2.2.1–2.2.4，p.143–144，單位：°C/10年，`sig` 代表通過 5% 顯著性檢定）

```json
{
  "baseline": "1961–1990",
  "national_6station_summary": {
    "long_term_1900_2022": {"annual": 0.15, "summer": 0.15, "winter": 0.15},
    "recent_50yr_1973_2022": {"annual": 0.25, "summer": 0.23, "winter": 0.29},
    "recent_30yr_1993_2022": {"annual": 0.27, "summer": 0.32, "winter": 0.21, "winter_sig": false}
  },
  "records": [
    {"station": "臺北", "period": "1993-2022", "mean": {"annual": [0.44, true], "summer": [0.46, true], "winter": [0.37, true]}, "tmax": {"annual": [0.55, true], "summer": [0.55, true], "winter": [0.41, true]}, "tmin": {"annual": [0.43, true], "summer": [0.49, true], "winter": [0.37, true]}, "dtr": {"annual": [0.12, true], "summer": [0.04, false], "winter": [0.09, false]}},
    {"station": "臺北", "period": "1973-2022", "mean": {"annual": [0.35, true], "summer": [0.32, true], "winter": [0.40, true]}, "tmax": {"annual": [0.32, true], "summer": [0.32, true], "winter": [0.38, true]}, "tmin": {"annual": [0.40, true], "summer": [0.38, true], "winter": [0.44, true]}, "dtr": {"annual": [0.02, false], "summer": [-0.02, false], "winter": [-0.05, false]}},
    {"station": "臺中", "period": "1993-2022", "mean": {"annual": [0.30, true], "summer": [0.32, true], "winter": [0.28, false]}, "tmax": {"annual": [0.23, true], "summer": [0.30, true], "winter": [0.23, false]}, "tmin": {"annual": [0.36, true], "summer": [0.40, true], "winter": [0.32, true]}, "dtr": {"annual": [-0.09, false], "summer": [-0.08, false], "winter": [-0.11, false]}},
    {"station": "臺中", "period": "1973-2022", "mean": {"annual": [0.34, true], "summer": [0.28, true], "winter": [0.43, true]}, "tmax": {"annual": [0.20, true], "summer": [0.18, true], "winter": [0.30, true]}, "tmin": {"annual": [0.42, true], "summer": [0.35, true], "winter": [0.53, true]}, "dtr": {"annual": [-0.20, true], "summer": [-0.16, true], "winter": [-0.23, true]}},
    {"station": "臺南", "period": "1993-2022", "mean": {"annual": [0.21, true], "summer": [0.23, true], "winter": [0.12, false]}, "tmax": {"annual": [-0.05, false], "summer": [-0.04, false], "winter": [-0.12, false]}, "tmin": {"annual": [0.37, true], "summer": [0.37, true], "winter": [0.30, true]}, "dtr": {"annual": [-0.40, true], "summer": [-0.38, true], "winter": [-0.38, true]}},
    {"station": "臺南", "period": "1973-2022", "mean": {"annual": [0.23, true], "summer": [0.20, true], "winter": [0.28, true]}, "tmax": {"annual": [0.01, false], "summer": [0.03, false], "winter": [-0.02, false]}, "tmin": {"annual": [0.38, true], "summer": [0.34, true], "winter": [0.46, true]}, "dtr": {"annual": [-0.36, true], "summer": [-0.28, true], "winter": [-0.41, true]}},
    {"station": "恆春", "period": "1993-2022", "mean": {"annual": [0.31, true], "summer": [0.33, true], "winter": [0.26, true]}, "tmax": {"annual": [0.11, false], "summer": [0.20, true], "winter": [0.02, false]}, "tmin": {"annual": [0.40, true], "summer": [0.45, true], "winter": [0.36, true]}, "dtr": {"annual": [-0.21, true], "summer": [-0.19, true], "winter": [-0.32, true]}},
    {"station": "恆春", "period": "1973-2022", "mean": {"annual": [0.21, true], "summer": [0.19, true], "winter": [0.24, true]}, "tmax": {"annual": [0.11, true], "summer": [0.11, true], "winter": [0.09, false]}, "tmin": {"annual": [0.32, true], "summer": [0.30, true], "winter": [0.38, true]}, "dtr": {"annual": [-0.20, true], "summer": [-0.16, true], "winter": [-0.27, true]}},
    {"station": "花蓮", "period": "1993-2022", "mean": {"annual": [0.21, true], "summer": [0.27, true], "winter": [0.12, false]}, "tmax": {"annual": [0.08, false], "summer": [0.18, true], "winter": [-0.01, false]}, "tmin": {"annual": [0.30, true], "summer": [0.36, true], "winter": [0.19, false]}, "dtr": {"annual": [-0.18, true], "summer": [-0.19, true], "winter": [-0.22, true]}},
    {"station": "花蓮", "period": "1973-2022", "mean": {"annual": [0.20, true], "summer": [0.20, true], "winter": [0.22, true]}, "tmax": {"annual": [0.20, true], "summer": [0.22, true], "winter": [0.19, true]}, "tmin": {"annual": [0.24, true], "summer": [0.23, true], "winter": [0.28, true]}, "dtr": {"annual": [-0.04, false], "summer": [-0.01, false], "winter": [-0.07, false]}},
    {"station": "臺東", "period": "1993-2022", "mean": {"annual": [0.23, true], "summer": [0.30, true], "winter": [0.10, false]}, "tmax": {"annual": [0.11, false], "summer": [0.16, true], "winter": [-0.02, false]}, "tmin": {"annual": [0.30, true], "summer": [0.37, true], "winter": [0.15, false]}, "dtr": {"annual": [-0.18, true], "summer": [-0.16, true], "winter": [-0.25, true]}},
    {"station": "臺東", "period": "1973-2022", "mean": {"annual": [0.20, true], "summer": [0.22, true], "winter": [0.21, true]}, "tmax": {"annual": [0.17, true], "summer": [0.19, true], "winter": [0.18, true]}, "tmin": {"annual": [0.26, true], "summer": [0.27, true], "winter": [0.26, true]}, "dtr": {"annual": [-0.07, true], "summer": [-0.06, false], "winter": [-0.10, true]}}
  ]
}
```

## 5. 圖表四：`taiwan_season_shift`（夏長冬短：百年測站季節伸縮動態圖）

### 5.1 `metadata.json`

```json
{
  "id": "taiwan_season_shift",
  "title": "臺灣 6 個百年測站夏長冬短變遷趨勢（百年 vs. 近 50 年）",
  "country": "taiwan",
  "topics": ["season_shift", "summer_extension", "winter_shortening"],
  "format": "d3-html",
  "entrypoint": "index.html",
  "height": 540,
  "source": "國家氣候變遷科學報告 2024 第二章表 2.2.5（中央氣象署，依李庭慧等人 2018 方法）",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "day/decade, °C/decade",
  "draft": false
}
```

### 5.2 視覺化與 D3.js 互動設計

* **圖表類型**：**雙向發散季節伸縮條（Diverging Seasonal Length Bars）＋起始／結束日偏移箭頭**。
  * 中央為 0 軸，右側橘紅色長條呈現**夏季延長（+day/decade）**，左側藍靛色長條呈現**冬季縮短（−day/decade）**。
  * 每列可展開或透過切換顯示「起始日提早／延後」與「結束日延後／提早」的組成拆解，右側輔以峰值溫度上升徽章（°C/decade）。
* **互動控制**：
  1. 切換按鈕：**百年趨勢（1921–2020）** vs. **近 50 年趨勢（1971–2020）**，使用 `d3.transition().duration(650)` 呈現近 50 年加速擴張／縮減的視覺張力。
  2. Hover 顯示詳細數據（起始、峰值、結束、長度、峰值溫度與 5% 顯著性）。
  3. 底部註明臺中 1971–2020 冬季長度原表印刷誤漏負號之勘誤說明（依正文 p.147 區間 -6.19 至 -12.20 天及起迄日變化校正為 `-10.35`）。

### 5.3 精確數據（表 2.2.5，p.149，單位：day/decade、°C/decade）

```json
{
  "baseline": "1961–1990",
  "note": "負值表示日期提早、日數減少；正值表示日期延後、日數增長或溫度上升。臺中 1971-2020 冬季長度依正文 p.147 校正為 -10.35。",
  "records": [
    {"station": "臺北", "period": "1921-2020", "summer": {"start": -2.81, "peak": -0.14, "end": 2.69, "length": 5.50, "peak_temp": 0.19}, "winter": {"start": 3.11, "peak": 0.01, "end": -3.11, "length": -6.22, "peak_temp": 0.20}},
    {"station": "臺北", "period": "1971-2020", "summer": {"start": -4.58, "peak": -0.77, "end": 3.50, "length": 8.08, "peak_temp": 0.33}, "winter": {"start": 6.09, "peak": 0.08, "end": -6.10, "length": -12.20, "peak_temp": 0.38}},
    {"station": "臺中", "period": "1921-2020", "summer": {"start": -2.73, "peak": 0.31, "end": 3.10, "length": 5.83, "peak_temp": 0.10}, "winter": {"start": 2.50, "peak": 0.02, "end": -2.42, "length": -4.92, "peak_temp": 0.19}},
    {"station": "臺中", "period": "1971-2020", "summer": {"start": -5.45, "peak": -0.55, "end": 5.14, "length": 10.60, "peak_temp": 0.22}, "winter": {"start": 5.83, "peak": 0.74, "end": -4.52, "length": -10.35, "peak_temp": 0.41}},
    {"station": "臺南", "period": "1921-2020", "summer": {"start": -5.60, "peak": 0.63, "end": 6.29, "length": 11.89, "peak_temp": 0.17}, "winter": {"start": 1.64, "peak": -0.10, "end": -1.79, "length": -3.42, "peak_temp": 0.14}},
    {"station": "臺南", "period": "1971-2020", "summer": {"start": -4.15, "peak": 0.10, "end": 4.77, "length": 8.92, "peak_temp": 0.17}, "winter": {"start": 13.87, "peak": 0.63, "end": -2.51, "length": -6.28, "peak_temp": 0.28}},
    {"station": "恆春", "period": "1921-2020", "summer": {"start": -4.42, "peak": 0.98, "end": 6.81, "length": 11.23, "peak_temp": 0.13}, "winter": {"start": 1.98, "peak": 0.15, "end": -1.53, "length": -3.51, "peak_temp": 0.09}},
    {"station": "恆春", "period": "1971-2020", "summer": {"start": -6.70, "peak": -0.78, "end": 6.18, "length": 12.88, "peak_temp": 0.20}, "winter": {"start": 4.67, "peak": 0.91, "end": -2.72, "length": -7.38, "peak_temp": 0.22}},
    {"station": "花蓮", "period": "1921-2020", "summer": {"start": -3.72, "peak": -0.04, "end": 3.62, "length": 7.34, "peak_temp": 0.17}, "winter": {"start": 2.51, "peak": 0.08, "end": -2.40, "length": -4.91, "peak_temp": 0.13}},
    {"station": "花蓮", "period": "1971-2020", "summer": {"start": -3.19, "peak": -0.28, "end": 3.12, "length": 6.31, "peak_temp": 0.20}, "winter": {"start": 5.02, "peak": 1.08, "end": -3.06, "length": -8.09, "peak_temp": 0.25}},
    {"station": "臺東", "period": "1921-2020", "summer": {"start": -5.06, "peak": 0.25, "end": 5.40, "length": 10.47, "peak_temp": 0.18}, "winter": {"start": 2.03, "peak": 0.07, "end": -1.90, "length": -3.92, "peak_temp": 0.10}},
    {"station": "臺東", "period": "1971-2020", "summer": {"start": -4.64, "peak": -0.63, "end": 3.84, "length": 8.48, "peak_temp": 0.20}, "winter": {"start": 3.84, "peak": 0.87, "end": -2.35, "length": -6.19, "peak_temp": 0.19}}
  ]
}
```

## 6. 對應 RAG 知識文件撰寫規格（`knowledge/taiwan/`）

請為上述 4 組圖表分別建立對應的正式 Markdown 文件，遵守以下規則：

* YAML frontmatter 必須設定 `draft: false`、`country: taiwan`、`year: 2024`、`source: '國家氣候變遷科學報告 2024 第二章：臺灣氣候變遷分析'`，並在 `chart_ids` 精確綁定對應的 `chart_id`。
* 內容結構須包含：`# 研究背景`、`## 主要觀測發現`（保留單位、期間、基準期、測站數與顯著性）、`## 海洋與環境影響`（明確區分歷史觀測與未來推估）、`## References`（附上報告頁碼與原始引用文獻）。

| 檔案路徑 | `chart_ids` | 應涵蓋之核心科學數據 |
| --- | --- | --- |
| `knowledge/taiwan/sea_level_rise.md` | `["taiwan_sea_level_vlm"]` | 1993–2015 絕對海平面 +2.2 ± 0.3 mm/yr、全球 +3.2 ± 0.1 mm/yr、ENSO/PDO 關聯、1961–2003 西北太平洋達全球 1.5 倍、西南沿海東石/箔子寮/塭港/後壁湖地層下陷數據 |
| `knowledge/taiwan/ocean_warming_acidification.md` | `["taiwan_surrounding_seas"]` | 臺灣海峽 1957–2016 增溫 1.4°C（+0.23°C/10年）、1998–2012 暖化停滯與 2012–2018 加速（+0.63°C/10年）、東海與南海比較、1993–2020 海洋酸化 -1.7×10⁻³ pH/yr 與未來 60–350 年 $\Omega < 1$ 推估 |
| `knowledge/taiwan/temperature_trends.md` | `["taiwan_station_temp_trends"]` | 6 百年測站平均溫加速（+0.15 → +0.25 → +0.27°C/10年，夏半年 +0.32°C/10年）、基準期 1961–1990、日最低溫升幅高於最高溫導致日夜溫差縮小（臺南 -0.40°C/10年）、臺北升溫最顯著 |
| `knowledge/taiwan/season_shift.md` | `["taiwan_season_shift"]` | 長週期日平均氣溫季節定義、夏季由 2 個月擴至 4–5 個月、冬季由 3 個多月縮至 1–2 個月、近 50 年夏季延長 6.31–12.88 天（恆春最多）與冬季縮短 6.19–12.20 天（臺北最多） |

## 7. Antigravity 完成後自我驗證清單

1. 所有 `metadata.json` 與 `data.json` 皆為合法 JSON，且 4 個 `chart_id` 全 repo 唯一、`draft` 皆為 `false`。
2. 4 個 `index.html` 直接以瀏覽器開啟（無需啟動任何 HTTP server）皆能完整呈現 D3.js 互動圖表、切換按鈕、動畫過場與 Tooltip，且 Console 零錯誤。
3. 確認沒有任何 `index.html` 呼叫相對路徑 `fetch()` / `d3.json()` / `d3.csv()`。
4. 確認 4 份 `knowledge/taiwan/*.md` 的 `chart_ids` 與 `metadata.json` 的 `id` 完全一致。
5. 執行 `python -m pytest -q` 確認所有單元測試通過。