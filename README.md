# OceanClimate RAG

> 臺灣氣候變遷科學報告（2024）檢索與互動視覺化系統｜四人課程專題｜v0.2

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Version](https://img.shields.io/badge/version-0.2-green)

## 1. 專案介紹 Overview

OceanClimate RAG 結合 Retrieval-Augmented Generation（RAG）與互動式資料視覺化，讓使用者以自然語言探索《國家氣候變遷科學報告 2024：現象、衝擊與調適》的科學證據。系統從 Markdown 與 PDF 知識庫檢索相關段落，透過大型語言模型生成繁體中文回答，附上文件引用，並展示與引用文件關聯的 Plotly（`plotly-json`）或 D3.js（`d3-html`）互動圖表。

研究範圍以《國家氣候變遷科學報告 2024》的 **第二章、第三章、第四章** 為主軸，目前各章節進度如下：

- **第二章：臺灣氣候變遷分析（`ch2`｜已完成正式資料與 4 組 D3.js v7 互動圖表）**：涵蓋過去歷史觀測趨勢，包含沿海海平面上升與地層下陷、周邊海域海溫階段變遷與海洋酸化、百年測站氣溫趨勢與日夜溫差縮小，以及夏長冬短季節變遷。
- **第三章：臺灣未來氣候變遷推估（`ch3`｜已完成正式資料與 5 組 D3.js v7 互動圖表）**：依據 CMIP6 統計降尺度 SSP 情境與全球暖化程度（GWL）之臺灣未來氣溫、季節長度、降雨、極端高低溫、極端降雨與乾旱、颱風、海平面與空氣品質推估。
- **第四章：臺灣氣候變遷衝擊（`ch4`｜已完成正式資料與 5 組 D3.js v7 互動圖表）**：彙編氣候變遷對臺灣水資源與淹水、坡地與海岸、糧食生產、陸域與海域生態、人類健康與城鄉規劃之領域衝擊。

設計目標是讓核心 RAG 與各章節圖表能平行開發：組員只需依規範提交對應章節的文件與圖表，不必修改核心 RAG 程式。

## 2. 系統架構 Architecture

```mermaid
flowchart TD
    U[使用者] --> UI[Streamlit Chat UI]
    UI --> API[FastAPI]
    API --> R[RAG Pipeline]
    Q[Markdown / PDF] --> I[Loader + Chunker]
    I --> E[OpenAI / Gemini Embeddings]
    E --> V[(ChromaDB)]
    R --> V
    V --> R
    R --> L[OpenAI / Gemini LLM]
    L --> C[引用正規化與檢查]
    C --> API
    C --> G[Chart Registry]
    F[metadata.json + figure.json / index.html] --> G
    G --> API
    API --> UI
```

| 技術 | 用途 |
| --- | --- |
| Python 3.11 | 建議開發環境 |
| Streamlit | 聊天介面、章節篩選、來源及圖表顯示 |
| FastAPI | RAG 與圖表 API |
| OpenAI / Gemini API | Embedding、追問改寫與回答生成（支援 OpenAI 相容端點） |
| ChromaDB | 本機持久化向量索引 |
| PyYAML / pypdf | Markdown metadata 與 PDF 文字解析 |
| Plotly / D3.js | 互動式圖表（支援 `plotly-json` 與 `d3-html`） |
| pytest | 單元測試 |

## 3. Repository 結構

```text
oceanclimate-rag/
├── app.py                     # Streamlit 前端（章節篩選、多輪追問與圖表分流渲染）
├── backend/
│   └── main.py                # FastAPI endpoints（v0.2.0，含 API 錯誤處理與 history 驗證）
├── rag/
│   ├── config.py              # 路徑、模型、門檻與 OpenAI/Gemini client 設定
│   ├── loader.py              # Markdown / PDF 讀取（依目錄判定 chapter）
│   ├── chunker.py             # 依標題、段落與表格結構切塊
│   ├── vector_store.py        # Embedding、索引、分章與相關性門檻檢索
│   └── pipeline.py            # 追問改寫、回答生成、引用正規化與重試、圖表配對
├── knowledge/
│   ├── ch2/                   # 第二章：臺灣氣候變遷分析（4 份正式文件＋template.md）
│   │   ├── sea_level_rise.md
│   │   ├── ocean_warming_acidification.md
│   │   ├── temperature_trends.md
│   │   └── season_shift.md
│   ├── ch3/                   # 第三章：臺灣未來氣候變遷推估（8 份正式文件＋template.md）
│   │   ├── overview_and_methods.md
│   │   ├── future_temperature.md
│   │   ├── future_rainfall.md
│   │   ├── extreme_temperature.md
│   │   ├── extreme_rainfall_drought.md
│   │   ├── typhoon_projection.md
│   │   ├── sea_level_projection.md
│   │   └── air_quality_projection.md
│   ├── ch4/                   # 第四章：臺灣氣候變遷衝擊（7 份正式文件＋template.md）
│   │   ├── water_resources.md
│   │   ├── slope_disaster.md
│   │   ├── coastal_impacts.md
│   │   ├── food_security.md
│   │   ├── ecosystem_impacts.md
│   │   ├── health_impacts.md
│   │   └── urban_rural_impacts.md
│   └── global/                # 跨章節／全球背景參考文件
├── visualizations/
│   ├── registry.py            # 自動發現與載入圖表（支援 plotly-json 與 d3-html）
│   ├── CHART_GUIDE_TEMPLATE.md # 各章節圖表操作與視覺化理論說明範本
│   ├── ch2/                   # 第二章 4 組自包含 D3.js v7 互動圖表與說明
│   │   ├── CHART_GUIDE.md     # 第二章動態圖表操作說明與視覺化設計理論
│   │   ├── taiwan_sea_level_vlm/
│   │   ├── taiwan_surrounding_seas/
│   │   ├── taiwan_station_temp_trends/
│   │   └── taiwan_season_shift/
│   ├── ch3/                   # 第三章 5 組自包含 D3.js v7 互動圖表與說明
│   │   ├── CHART_GUIDE.md     # 第三章動態圖表操作說明與視覺化設計理論
│   │   ├── ch3_temp_projection/
│   │   ├── ch3_gwl_extremes_dashboard/
│   │   ├── ch3_rainfall_projection/
│   │   ├── ch3_typhoon_projection/
│   │   └── ch3_sea_level_projection/
│   └── ch4/                   # 第四章 5 組自包含 D3.js v7 互動圖表與說明
│       ├── CHART_GUIDE.md     # 第四章動態圖表操作說明與視覺化設計理論
│       ├── ch4_water_seasonality/
│       ├── ch4_slope_collapse/
│       ├── ch4_coastal_inundation/
│       ├── ch4_food_production/
│       └── ch4_forest_shift/
├── data/                      # 規格文件與組員原始資料（可依章節建立子目錄）
├── scripts/
│   ├── ingest.py              # 建立／更新向量索引
│   └── calibrate.py           # 校準 RAG_MAX_DISTANCE 相關性門檻
├── tests/test_core.py         # 單元測試（21 項）
├── storage/                   # 執行後產生，不提交 Git
├── .env.example               # 環境設定範本
├── .gitignore
├── requirements.txt
├── CONTRIBUTING.md            # 協作規範
└── README.md
```

### 已收錄之第二章知識庫與互動圖表（v0.2）

資料來源均為《國家氣候變遷科學報告 2024》第二章〈臺灣氣候變遷分析〉：

| 圖表 ID（`format: d3-html`） | 高度 | 對應知識庫文件 | 核心內容與互動功能 |
| --- | --- | --- | --- |
| `taiwan_sea_level_vlm` | `600px` | `knowledge/ch2/sea_level_rise.md` | 19 潮位站海平面上升與地層垂直變動（1993–2015）：臺灣簡化地圖＋棒棒糖圖雙向聯動、TG vs. 衛星／地層下陷熱區／相對海平面風險視角與排序切換（表 2.5.1）。 |
| `taiwan_surrounding_seas` | `560px` | `knowledge/ch2/ocean_warming_acidification.md` | 3 分頁互動：臺灣海峽百年海溫 6 階段斜率動畫（1870–2018）、四大海域海溫／海平面比較、海洋酸化速率（`-0.0017 pH/yr`）與未來 60–350 年 $\Omega < 1$ 風險分界（2.5 節）。 |
| `taiwan_station_temp_trends` | `560px` | `knowledge/ch2/temperature_trends.md` | 6 百年測站氣溫趨勢（1973–2022／1993–2022）：最高溫 vs. 最低溫啞鈴圖、日夜溫差發散長條、全年／夏冬切換與 5% 顯著性實心／空心標示（表 2.2.1–2.2.4）。 |
| `taiwan_season_shift` | `540px` | `knowledge/ch2/season_shift.md` | 6 百年測站夏長冬短（百年 vs. 近 50 年）：雙向發散季節伸縮條、起迄日偏移拆解與峰值溫度徽章，含臺中 1971–2020 冬季長度 `-10.35` 勘誤註記（表 2.2.5）。 |

> 完整操作步驟、互動功能與對應資訊視覺化理論依據請見 [visualizations/ch2/CHART_GUIDE.md](visualizations/ch2/CHART_GUIDE.md)。

### 已收錄之第三章知識庫與互動圖表

資料來源均為《國家氣候變遷科學報告 2024》第三章〈臺灣未來氣候變遷推估〉（p.205–268），數值皆為**未來情境推估**（統計降尺度基期 `1995–2014`；颱風為 CMIP5 `RCP8.5` 動力降尺度）：

| 圖表 ID（`format: d3-html`） | 高度 | 對應知識庫文件 | 核心內容與互動功能 |
| --- | --- | --- | --- |
| `ch3_temp_projection` | `580px` | `knowledge/ch3/future_temperature.md` | 3 分頁：SSP 情境分歧漏斗（短期 0.6–0.8℃ → 世紀末 SSP1-2.6 `+1℃` vs. SSP5-8.5 `+3.4℃`）、GWL 臺灣 vs. 全球啞鈴圖、夏長冬短「第二章觀測 → 第三章推估」發散長條（SSP5-8.5 冬季 2060 年消失）（圖 3.2.1–3.2.6）。 |
| `ch3_gwl_extremes_dashboard` | `600px` | `knowledge/ch3/extreme_temperature.md` 等 5 份 | GWL 1.5–4℃ 下 9 項指標（ΔT、TX36、HWDI、TNx、TNn、CWDI、年雨量、Rx1day、CDD）小倍數總覽與標準化成長曲線，含指標篩選與「最後 1℃ 占比」排序聯動。 |
| `ch3_rainfall_projection` | `580px` | `knowledge/ch3/future_rainfall.md`、`extreme_rainfall_drought.md` | 3 分頁：年雨量訊號 vs. 模式範圍（SSP5-8.5 `−6%～+83%`）、乾季越乾／濕季越濕區間圖（實心／空心編碼模式一致性）、rv10／rv50 重現期暴雨（GWL 4℃ 的 10 年一遇 ≈ 現今 50 年一遇）。 |
| `ch3_typhoon_projection` | `580px` | `knowledge/ch3/typhoon_projection.md` | 3 分頁：颱風指標配對發散長條（個數 `−10%／−50%`、強颱頻率 `+105%／+60%`，可排序）、每年侵臺個數區間左移動畫、強度↑ × 頻率↓ → 年累積雨量拆解（圖 3.5.24–3.5.27）。 |
| `ch3_sea_level_projection` | `560px` | `knowledge/ch3/sea_level_projection.md` | 基隆、高雄 vs. 全球平均世紀末海平面上升（`0.41–0.82 m`）點圖＋模式四分位差、與全球差值視角、情境聚焦與地圖雙向聯動（3.4 節）。 |

`knowledge/ch3/overview_and_methods.md`（降尺度資料、IPCC 各版本比較與本章摘要）與 `air_quality_projection.md`（GWL 2℃／4℃ 空氣品質）亦已納入索引。

> 完整操作步驟、互動功能與對應資訊視覺化理論依據請見 [visualizations/ch3/CHART_GUIDE.md](visualizations/ch3/CHART_GUIDE.md)。

### 已收錄之第四章知識庫與互動圖表

資料來源均為《國家氣候變遷科學報告 2024》第四章〈臺灣氣候變遷衝擊〉（p.269–527）。各領域使用的情境與基期不同，並同時包含**未來推估**與**歷史統計**，圖表右上角徽章會標示類型：

| 圖表 ID（`format: d3-html`） | 高度 | 對應知識庫文件 | 核心內容與互動功能 |
| --- | --- | --- | --- |
| `ch4_water_seasonality` | `610px` | `knowledge/ch4/water_resources.md` | 4 分頁：各區豐枯水期流量／雨量變化與模式範圍（可切換 4 種情境）、連續不降雨日增幅、低流量天數增幅、現況豐枯比例（南部枯水期僅 `11%`）（p.279–289）。 |
| `ch4_slope_collapse` | `520px` | `knowledge/ch4/slope_disaster.md` | 北、中、南部集水區平均崩塌率區間圖，含地區聚焦（圖 4.2.2.1，p.314–316）。 |
| `ch4_coastal_inundation` | `610px` | `knowledge/ch4/coastal_impacts.md` | 2 分頁：GWL 1.5℃ vs. 2℃ 縣市淹沒占比啞鈴圖（雲林縣 `4.30%` 最高，可排序、地圖聯動）、颱風暴潮與巨浪級距變化（表 4.3.2.1，p.333、336）。 |
| `ch4_food_production` | `560px` | `knowledge/ch4/food_security.md` | 2 分頁：水稻與玉米產量改變率（RCP8.5 世紀末 `−18%`／`−17%`）、2007–2021 年養殖漁業重大災損，可切換線性／對數刻度（p.354–355、375–377）。 |
| `ch4_forest_shift` | `570px` | `knowledge/ch4/ecosystem_impacts.md` | 2 分頁：4 種高海拔森林 2100 年剩餘適生面積（臺灣水青岡 RCP8.5 僅 `0.87%`）、適生海拔上移（p.411、417–418）。 |

`knowledge/ch4/health_impacts.md`（人類健康）與 `urban_rural_impacts.md`（城鄉）亦已納入索引，未另製圖表。

> 完整操作步驟、互動功能與對應資訊視覺化理論依據請見 [visualizations/ch4/CHART_GUIDE.md](visualizations/ch4/CHART_GUIDE.md)。

## 4. 快速開始 Quick Start

### 4.1 前置需求

安裝 Python 3.11、Git，並準備 **OpenAI API Key** 或 **Google Gemini API Key**（二選一即可，均需網路連線）。注意：ChatGPT 訂閱不包含 OpenAI API 額度；若使用 Gemini API，可至 Google AI Studio 申請免費層金鑰進行課程 DEMO。以下指令均在包含 `requirements.txt` 的 repo 根目錄執行。

若使用 GitHub，先從實際 repository 頁面複製 clone URL，執行 `git clone <repo-url>`（替換占位符），再進入下載的資料夾。若使用 ZIP，直接解壓縮並進入專案資料夾。

### 4.2 建立環境

Windows PowerShell：

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### 4.3 設定 API（OpenAI 或 Gemini 二選一）

#### 方式 A：使用 OpenAI API Key

編輯 `.env`：

```dotenv
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
RAG_MAX_DISTANCE=
```

#### 方式 B：使用 Google Gemini API Key（免費層可用，免改程式碼）

Google Gemini API 官方提供 OpenAI 相容端點，系統使用的 `openai` SDK 會自動讀取 `OPENAI_BASE_URL`，且 ChromaDB 會依 `EMBEDDING_MODEL` 名稱自動分開建立索引集合，因此**完全不需要修改任何程式碼**：

1. 前往 [Google AI Studio](https://aistudio.google.com/apikey) 登入 Google 帳號並建立一組 API Key。
2. 編輯 `.env`，將 Gemini API Key 填入 `OPENAI_API_KEY`，並設定相容端點與 Gemini 模型：

```dotenv
OPENAI_API_KEY=your_gemini_api_key_here
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
OPENAI_MODEL=gemini-2.5-flash
EMBEDDING_MODEL=gemini-embedding-001
RAG_MAX_DISTANCE=
```

3. 儲存 `.env` 後，執行 `python -m scripts.ingest` 建立 Gemini 向量索引，再執行 `python -m scripts.calibrate` 校準 `RAG_MAX_DISTANCE`。

> **注意事項**：
> - 請替換金鑰占位符，**切勿提交 `.env`** 或在群組中分享金鑰。
> - 在 OpenAI 與 Gemini 之間切換（或更換任何 `EMBEDDING_MODEL`）後，務必重新執行 `python -m scripts.ingest` 與 `python -m scripts.calibrate`。
> - `RAG_MAX_DISTANCE` 留空代表不過濾，待下方校準後再填入。
> - 使用 Gemini 免費額度時若短時間頻繁提問可能觸發 `429` 速率限制，稍候幾秒重試即可。

### 4.4 建立知識庫索引

目前 `knowledge/ch2/` 已內建 4 份正式文件（`draft: false`），可直接建立索引；若要新增第三、四章或跨章節文件，請將正式 Markdown 或文字型 PDF 放入對應的 `knowledge/` 子目錄，並將 `draft` 改為 `false` 或移除該欄位（各目錄內建的 `template.md` 為草稿，不會被索引）。

```bash
python -m scripts.ingest
```

索引保存在 `storage/chroma/`。每次執行會重新向量化目前文件並移除已不存在的舊 chunk，可能產生 API 費用。不要同時執行多個 ingestion；建議先停止後端再更新索引。

> **從舊版 v0.1 升級提醒**：v0.2 將向量庫篩選欄位由 `country` 改為 `chapter`。若本機已存在舊版 `storage/chroma/`，請先刪除該資料夾後再重新執行 `python -m scripts.ingest`，避免分章檢索找不到資料。

#### 校準相關性門檻（`RAG_MAX_DISTANCE`）

不同 Embedding 模型的 cosine distance 分布差異很大，請勿自行猜測門檻值。建立索引後執行校準腳本，觀察 8 個相關問題與 8 個無關問題的未過濾最小距離：

```bash
python -m scripts.calibrate
```

若兩組距離有清楚分離區間，再將合適數值填入 `.env` 的 `RAG_MAX_DISTANCE`（若兩組重疊則暫留空白，勿硬設單一值）。設定後重啟後端即可套用。

### 4.5 啟動後端與前端

Terminal 1（啟用虛擬環境）：

```bash
python -m uvicorn backend.main:app --reload
```

Terminal 2（同一 repo 根目錄，重新啟用虛擬環境）：

```bash
python -m streamlit run app.py
```

| 服務 | 網址 |
| --- | --- |
| 聊天介面 | http://localhost:8501 |
| Swagger API 文件 | http://127.0.0.1:8000/docs |
| 健康檢查 | http://127.0.0.1:8000/health |

在聊天介面側欄選擇報告章節（例如「第二章：臺灣氣候變遷分析 (ch2)」或「全部章節 (all)」）並輸入問題，例如：

- 「臺灣海峽 1998–2012 年的暖化停滯與 2012 年後的變化為何？臺灣附近海域的海洋酸化速率是多少？」
- 「臺灣西南沿海哪些潮位站的地層下陷最嚴重？與絕對海平面上升相比如何？」
- 「臺灣近 50 年夏長冬短的趨勢為何？哪個測站夏季延長最多、冬季縮短最多？」
- 「在不同 SSP 情境下，臺灣本世紀末會增溫多少？SSP1-2.6 和 SSP5-8.5 相差多少？」（第三章）
- 「本世紀末基隆和高雄的海平面在不同排放情境下預計上升多少？」（第三章）
- 「全球暖化 2℃ 時，臺灣哪些縣市的海平面上升淹沒面積占比最高？」（第四章）
- 「到 2100 年，臺灣水青岡等高海拔森林的適生面積還剩多少？」（第四章）

回答內容取決於實際索引的文件。選擇「全部章節」時不限制章節；選擇特定章節（`ch2`、`ch3`、`ch4`）時會同時檢索該章節與 `global` 背景文件。

### 4.6 單獨預覽 D3.js 互動圖表（免 OpenAI 金鑰）

所有 `d3-html` 圖表皆為單檔自包含設計（數據直接內嵌於 `index.html`，不依賴本地相對路徑讀取）。若僅需檢視或驗收圖表互動效果，**無須設定 OpenAI API 金鑰或啟動前後端**：

- **直接開啟**：在檔案總管中雙擊任一圖表的 `index.html`（例如 `visualizations/ch2/taiwan_surrounding_seas/index.html`）即可於瀏覽器中互動檢視（需連網載入 D3.js v7 CDN）。
- **或以本機靜態伺服器預覽**：

```bash
python -m http.server 8766 --directory visualizations/ch2
```

啟動後於瀏覽器開啟 `http://127.0.0.1:8766/taiwan_sea_level_vlm/index.html`（或替換為其他圖表目錄名稱）即可。

## 5. RAG 核心流程

**Offline ingestion**：讀取 Markdown/PDF → 擷取 metadata（PDF 保留頁碼，章節依目錄判定）→ **結構化切塊**（依 Markdown 標題分節並於每段開頭附上標題路徑、以段落為單位合併至 1200 字元內；表格盡量完整保留，超長時依列分割並重複表頭；超長段落依標點切分，單句超長再以 200 字元重疊切分；同時相容無標題純文字／PDF）→ OpenAI / Gemini Embedding → ChromaDB。

**Online retrieval & generation**：
1. **追問改寫（有對話歷史時）**：前端自動傳送目前章節中最近最多 3 筆有來源的問答歷史；後端先移除歷史回答中的舊 `[S1]` 標記，呼叫模型將追問改寫為可獨立理解的完整問題（無歷史時跳過改寫，歷史絕不進入 `evidence`）。
2. **向量檢索與相關性門檻**：將（改寫後的）問題向量化 → cosine distance 向量搜尋（預設 top 5）→ 若已設定 `RAG_MAX_DISTANCE`，過濾掉距離大於門檻的結果；全數過濾時直接回傳「知識庫中找不到與此問題相關的資料。」且不呼叫對話模型。
3. **生成回答與引用正規化／重試**：將證據與問題送給 LLM → 自動將 `[S1, S2]`、`[S1，S2]`、`[S1、S2]`、`【S1】`、`［S1］` 等寫法統一正規化為 `[S1][S2]` → 檢查所有引用編號皆存在於本次證據；若缺少有效引用或出現不存在編號，附可用編號清單自動重試一次 → 回傳被引用的來源與對應 `chart_ids`。

目前章節篩選由 UI 或 API 指定，尚未實作自動章節辨識、BM25、reranking 或 NLI。

## 6. 組員如何新增 Markdown / PDF

以第三章為例，複製 `knowledge/ch3/template.md` 並改名為 `future_temperature.md`：

```markdown
---
draft: true
title: 臺灣未來氣溫變化推估
chapter: ch3
source: '國家氣候變遷科學報告 2024 第三章：臺灣未來氣候變遷推估'
source_url: 'https://tccip.ncdr.nat.gov.tw/'
year: 2024
topics:
  - temperature_projection
  - ssp_scenarios
chart_ids:
  - ch3_temp_projection
---

# 研究背景
填入有科學證據支持的背景。

## 主要推估發現
填入不同排放情境（如 SSP1-2.6、SSP2-4.5、SSP5-8.5）的數值、期間、單位與基準期。

## 海洋與環境影響
整理研究結果與不確定性，明確區分歷史觀測與未來推估。

## References
列出完整來源與報告頁碼。
```

| 欄位 | 說明 |
| --- | --- |
| `draft` / `demo` | true 時跳過索引；正式完成後改為 false 或移除 |
| `title` | 文件標題 |
| `chapter` | 方便閱讀；程式實際依 `knowledge/` 下第一層目錄（`ch2`/`ch3`/`ch4`/`global`）判定 |
| `source`, `source_url`, `year` | 報告章節名稱、網址、出版年（未知可留 null） |
| `topics` | 主題標籤，目前保留於 metadata，未用於檢索過濾 |
| `chart_ids` | 對應圖表 ID 清單，須與圖表 `metadata.json` 一致 |

PDF 可直接放入對應章節目錄，系統逐頁抽取文字。掃描版 PDF 需先轉成可搜尋文字；PDF 本身不會自動取得 Markdown 的來源欄位或圖表 ID，可另寫有引用的 Markdown 連結圖表。

資料完成後重新執行 `python -m scripts.ingest`。請保留原始來源、觀測或推估區域、期間、單位、基準期，並明確區分歷史觀測與未來推估。

## 7. 組員如何新增視覺化圖表

每張圖表使用獨立目錄（置於 `visualizations/<chapter>/<chart_id>/`），支援 `plotly-json` 與 `d3-html` 兩種格式：

#### 方式 A：`plotly-json`（Plotly 圖表）

```text
visualizations/ch3/ch3_temp_projection/
├── metadata.json    # 必要
├── figure.json      # 必要
├── chart.py         # 選用：供重現圖表
└── data.csv         # 選用：原始資料
```

`metadata.json` 範本（先標記草稿，正式資料完成後改為 `false`）：

```json
{
  "id": "ch3_temp_projection",
  "title": "臺灣未來氣溫推估",
  "chapter": "ch3",
  "topics": ["temperature_projection"],
  "format": "plotly-json",
  "entrypoint": "figure.json",
  "source": "國家氣候變遷科學報告 2024 第三章",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "°C",
  "draft": true
}
```

以下為組員可自行建立的 `chart.py` 範例（需自行提供真實 `data.csv`，包含 `year`、`temp` 欄位）：

```python
from pathlib import Path
import pandas as pd
import plotly.express as px

root = Path(__file__).resolve().parent
df = pd.read_csv(root / "data.csv").sort_values("year")
fig = px.line(df, x="year", y="temp", labels={"year": "Year", "temp": "Temperature Anomaly (°C)"})
# 正式圖表請補上排放情境、來源、期間與基準期。
fig.write_json(root / "figure.json")
```

從 repo 根目錄執行 `python visualizations/ch3/ch3_temp_projection/chart.py`。

#### 方式 B：`d3-html`（單檔自包含 D3.js 互動圖表）

```text
visualizations/ch2/taiwan_sea_level_vlm/
├── metadata.json    # 必要
├── index.html       # 必要（單檔自包含，資料內嵌於 <script>）
└── data.json        # 建議：保留原始數據供追溯與重現（或 data.csv）
```

`metadata.json` 範本（`height` 為選用欄位，控制 Streamlit iframe 高度，預設 `560` px）：

```json
{
  "id": "taiwan_sea_level_vlm",
  "title": "臺灣沿海 19 個潮位站海平面上升與地層變動（1993–2015）",
  "chapter": "ch2",
  "topics": ["sea_level_rise", "land_subsidence"],
  "format": "d3-html",
  "entrypoint": "index.html",
  "height": 600,
  "source": "國家氣候變遷科學報告 2024 第二章表 2.5.1（摘自 Lan et al., 2017, Table 1）",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "mm/yr",
  "draft": false
}
```

`index.html` 會在 Streamlit `components.html()` 的 `srcdoc` iframe 中渲染，因此須將資料直接內嵌於 `<script>`（避免相對路徑 `fetch()` / `d3.json()` 跨來源失敗），並於同目錄保留 `data.json` 或 `data.csv` 供資料追溯。

確認圖表正確後移除 metadata 的草稿標記，並在相關 Markdown 的 `chart_ids` 加入對應圖表 ID，重新索引文件。

#### 必要配套文件：動態圖表操作說明與視覺化設計理論（`CHART_GUIDE.md`）

每章組員於提交互動圖表時，**必須同步建立或更新所屬章節之 `visualizations/<chapter>/CHART_GUIDE.md`**，供系統使用者操作與課程報告說明設計理念：

1. 複製範本 [visualizations/CHART_GUIDE_TEMPLATE.md](visualizations/CHART_GUIDE_TEMPLATE.md) 至 `visualizations/<chapter>/CHART_GUIDE.md`（撰寫品質與架構請參考第二章完成範例 [visualizations/ch2/CHART_GUIDE.md](visualizations/ch2/CHART_GUIDE.md)）。
2. 每張圖表須包含四項內容：
   - **基本資訊**：檔案路徑、格式、高度、對應知識庫與報告頁碼／基準期。
   - **動態互動操作說明**：每個分頁、按鈕、排序、篩選、播放動畫與 Hover Tooltip 的操作方式與觀察重點。
   - **視覺化設計與理論依據**：說明圖表類型與視覺編碼所依據的資訊視覺化理論（如 Munzner What–Why–How 與通道有效性、Cleveland & McGill 知覺排序、Shneiderman 探索原則、Tufte 資料墨水比與圖表誠信、Heer & Robertson 動態過場、不確定性／顯著性編碼）。
   - **設計取捨**：簡述為何不採用其他常見但較不適宜的圖表形式（如圓餅圖、雙 Y 軸等）。
3. `CHART_GUIDE.md` 僅供文件說明與報告查核，不影響 `registry.py` 自動掃描（Registry 僅讀取 `metadata.json`）。

Registry 會遞迴尋找 `metadata.json`，要求 ID 全 repo 唯一、格式為 `plotly-json` 或 `d3-html`、entrypoint 指向同一圖表目錄內存在的檔案。`demo: true` 或 `draft: true` 的圖表不會載入。主程式不執行組員的 Python 程式，也不支援直接載入 PNG。若只有圖表更新而 Markdown 不變，不必重新向量化。

圖表只有在相關文件被回答引用且 ID 存在於 Registry 時才會隨回答顯示；不是所有檢索到的圖表都會展示。

## 8. API 介面

| Method | Endpoint | 功能 |
| --- | --- | --- |
| GET | `/health` | 確認 API 程序可回應（不驗證 OpenAI 或索引） |
| POST | `/api/chat` | 檢索、回答、引用及圖表 ID |
| GET | `/api/charts` | 可用圖表 metadata 清單 |
| GET | `/api/charts/{chart_id}` | 指定圖表酬載（含 `id`、`title`、`format`；`plotly-json` 含 `figure`，`d3-html` 含 `height` 與 `html`）；未知 ID 回傳 404 |

在 Swagger 的 `/api/chat` 使用以下 request body（`history` 為選用欄位，供多輪追問改寫使用）：

```json
{
  "question": "那南部呢？",
  "chapter": "ch2",
  "history": [
    {
      "question": "臺灣的海平面上升情形？",
      "answer": "1993–2015 年臺灣沿海絕對海平面平均上升 2.2 ± 0.3 mm/yr。"
    }
  ]
}
```

- `question`：長度 1–4000 字元。
- `chapter`：可為 `ch2`、`ch3`、`ch4`、`global` 或 `null`（全部章節）。
- `history`：選用，預設 `[]`，最多 3 筆（超過回傳 `422`）；每筆含 `question`（1–4000 字元）與 `answer`（1–8000 字元）。
- **API 錯誤狀態碼**：金鑰／權限／模型名稱／連線／請求錯誤回 `502`、速率或額度上限回 `429`、模型服務逾時回 `504`，回應 `detail` 皆為繁體中文提示且不洩漏金鑰或原始錯誤。

回傳格式示意：

```json
{
  "answer": "依據檢索文件整理的回答 [S1]。",
  "sources": [
    {"id":"S1","document":"knowledge/ch2/ocean_warming_acidification.md","chapter":"ch2","title":"臺灣周邊海域海溫變遷、海平面與海洋酸化","text":"被檢索到的原文片段","chart_ids":["taiwan_surrounding_seas"]}
  ],
  "chart_ids": ["taiwan_surrounding_seas"]
}
```

實際來源還包含 distance 及文件可用的 metadata，例如 `source_url`、`page`。沒有檢索結果或引用編號檢查失敗時，系統會回傳提示與空的 `sources`、`chart_ids`。

`GET /api/charts/{chart_id}` 會依圖表格式回傳統一酬載：

- `d3-html`：`{"id": "taiwan_surrounding_seas", "title": "...", "format": "d3-html", "height": 560, "html": "<!DOCTYPE html>..."}`
- `plotly-json`：`{"id": "...", "title": "...", "format": "plotly-json", "figure": {...}}`

## 9. 四人協作與 Git Workflow

以下為依《國家氣候變遷科學報告 2024》章節規劃之分工，可由小組調整：

| 成員 | 分支 | 負責章節／目錄 |
| --- | --- | --- |
| RAG 負責人 | `feature/rag` | `rag/`、`backend/`、`app.py`、`scripts/`、`tests/` |
| 組員 A | `feature/ch2` | 第二章（臺灣氣候變遷分析）：`knowledge/ch2/`、`visualizations/ch2/`、`data/ch2/` |
| 組員 B | `feature/ch3` | 第三章（臺灣未來氣候變遷推估）：`knowledge/ch3/`、`visualizations/ch3/`、`data/ch3/` |
| 組員 C | `feature/ch4` | 第四章（臺灣氣候變遷衝擊）：`knowledge/ch4/`、`visualizations/ch4/`、`data/ch4/` |

以組員 B 第一次開發第三章為例：

```bash
git switch main
git pull origin main
git switch -c feature/ch3
# 新增文件與圖表後：
git add knowledge/ch3 visualizations/ch3
git commit -m "feat: add Ch3 climate projection knowledge and charts"
git push -u origin feature/ch3
```

若另外新增 `data/ch3/`，也需將該目錄加入 commit。已有分支時使用 `git switch feature/ch3`，不需再次建立。推送後在 GitHub 開 Pull Request 至 main，由小組檢查資料來源、圖表 ID、檔案格式及測試結果後合併。合併後各自同步 main，RAG 負責人重新索引並驗證回答與圖表。

不要提交 `.env`、`.venv/`、`storage/` 或未經確認的大型資料；大型原始資料應另行協調儲存方式。更多規範見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 10. 測試與驗收

```bash
python -m pytest -q
```

現有 21 項離線單元測試（不需金鑰、不連網）涵蓋：
- 結構化切塊（含基本重疊切塊、Markdown 標題路徑、不產出純標題段落、表格保留／重複表頭與無標題 PDF 純文字）
- 文件草稿排除、第二章 4 份文件／4 組圖表連結驗證，以及第三章 8 份文件與 5 組圖表、第四章 7 份文件與 5 組圖表的雙向連結驗證
- Registry 掃描、`d3-html` 載入與預設高度、草稿／示意圖表排除、重複 ID、路徑穿越、不支援格式與 `plotly-json` 向下相容
- 後端 `/api/charts`、`/api/charts/{chart_id}`（含 `404`）與 `/api/chat` 各類 OpenAI／Gemini API 錯誤狀態碼（`502`/`429`/`504`）
- 引用正規化與失敗重試、相關性門檻過濾不呼叫對話模型，以及追問改寫、移除舊引用標記與 `history` 超過 3 筆回傳 `422`

每次整合前建議確認：

- [ ] 正式 Markdown / PDF 有可追溯報告頁碼與來源，且已重新索引。
- [ ] 已執行 `python -m scripts.calibrate` 檢視距離分布，確認 `RAG_MAX_DISTANCE` 設定合理。
- [ ] 圖表（`plotly-json` 或 `d3-html`）可正常讀取與渲染、ID 唯一、資料單位與期間正確。
- [ ] 已同步建立／更新 `visualizations/<chapter>/CHART_GUIDE.md`（含動態圖表操作說明、對應視覺化理論依據與設計取捨）。
- [ ] `/health`、`/api/charts` 正常回應。
- [ ] `/api/chat` 能回傳有效引用、支援連續追問，且無關問題會回傳找不到相關資料。
- [ ] 聊天介面能顯示對應圖表；缺少證據時不應捏造數字。
- [ ] Git 未包含 `.env` 金鑰、向量索引或不必要的大型檔案。

## 11. 常見問題 Troubleshooting

| 問題 | 檢查方式 |
| --- | --- |
| ModuleNotFoundError | 確認虛擬環境已啟用並安裝 requirements |
| API 429 / 502 / 504 | 檢查金鑰與權限、速率／額度上限、`OPENAI_MODEL` 名稱，以及使用 Gemini 時 `OPENAI_BASE_URL` 是否為 `https://generativelanguage.googleapis.com/v1beta/openai/` |
| 知識庫沒有足夠資料 | 確認文件非草稿、PDF 有文字層、已執行 `python -m scripts.ingest`、章節選擇正確 |
| 找不到與此問題相關的資料 | 若相關問題也被擋掉，表示 `RAG_MAX_DISTANCE` 過嚴；請重跑 `python -m scripts.calibrate` 調整或暫留空白 |
| 圖表未顯示 | 檢查 metadata、entrypoint、draft/demo、chart_ids 與回答引用 |
| Duplicate chart id | 修改重複 ID 並同步 Markdown，再重新索引 |
| 前端無法連線 | 確認後端已啟動且 8000 port 可用 |
| 修改文件後回答仍舊 | 停止後端，重新 ingestion，再啟動後端 |
| 從 v0.1 升級後選章節查無資料 | 刪除舊版 `storage/chroma/` 後重新執行 `python -m scripts.ingest` |
