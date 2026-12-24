# OceanClimate RAG

> 臺灣氣候變遷科學報告（2024）檢索與互動視覺化系統｜四人課程專題｜v0.2

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Version](https://img.shields.io/badge/version-0.2-green)

## 1. 專案介紹 Overview

OceanClimate RAG 結合 Retrieval-Augmented Generation（RAG）與互動式資料視覺化，讓使用者以自然語言探索《國家氣候變遷科學報告 2024：現象、衝擊與調適》的科學證據。系統從 Markdown 與 PDF 知識庫檢索相關段落，透過大型語言模型生成繁體中文回答，附上文件引用，並展示與引用文件關聯的 Plotly（`plotly-json`）或 D3.js（`d3-html`）互動圖表。

研究範圍以《國家氣候變遷科學報告 2024》的 **第二章、第三章、第四章** 為主軸，目前各章節進度如下：

- **第二章：臺灣氣候變遷分析（`ch2`｜已完成正式資料與 4 組 D3.js v7 互動圖表）**：涵蓋過去歷史觀測趨勢，包含沿海海平面上升與地層下陷、周邊海域海溫階段變遷與海洋酸化、百年測站氣溫趨勢與日夜溫差縮小，以及夏長冬短季節變遷。
- **第三章：臺灣未來氣候變遷推估（`ch3`｜待組員補齊）**：依據 IPCC AR6 共享社會經濟路徑（SSP）情境之臺灣未來氣溫、降雨、極端天氣與海平面推估。
- **第四章：臺灣氣候變遷衝擊（`ch4`｜待組員補齊）**：彙編氣候變遷對臺灣水資源與淹水、坡地與海岸、糧食生產、陸域與海域生態、人類健康與城鄉規劃之領域衝擊。

設計目標是讓核心 RAG 與各章節圖表能平行開發：組員只需依規範提交對應章節的文件與圖表，不必修改核心 RAG 程式。

## 2. 系統架構 Architecture

```mermaid
flowchart TD
    U[使用者] --> UI[Streamlit Chat UI]
    UI --> API[FastAPI]
    API --> R[RAG Pipeline]
    Q[Markdown / PDF] --> I[Loader + Chunker]
    I --> E[OpenAI Embeddings]
    E --> V[(ChromaDB)]
    R --> V
    V --> R
    R --> L[OpenAI LLM]
    L --> C[引用編號檢查]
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
| OpenAI API | Embedding 與回答生成 |
| ChromaDB | 本機持久化向量索引 |
| PyYAML / pypdf | Markdown metadata 與 PDF 文字解析 |
| Plotly / D3.js | 互動式圖表（支援 `plotly-json` 與 `d3-html`） |
| pytest | 單元測試 |

## 3. Repository 結構

```text
oceanclimate-rag/
├── app.py                     # Streamlit 前端（依章節篩選與圖表分流渲染）
├── backend/
│   └── main.py                # FastAPI endpoints（v0.2.0）
├── rag/
│   ├── config.py              # 路徑、模型及環境設定
│   ├── loader.py              # Markdown / PDF 讀取（依目錄判定 chapter）
│   ├── chunker.py             # 文字切割
│   ├── vector_store.py        # Embedding、索引、分章檢索
│   └── pipeline.py            # 回答生成、引用與圖表配對
├── knowledge/
│   ├── ch2/                   # 第二章：臺灣氣候變遷分析（4 份正式文件＋template.md）
│   │   ├── sea_level_rise.md
│   │   ├── ocean_warming_acidification.md
│   │   ├── temperature_trends.md
│   │   └── season_shift.md
│   ├── ch3/                   # 第三章：臺灣未來氣候變遷推估（待補齊）
│   ├── ch4/                   # 第四章：臺灣氣候變遷衝擊（待補齊）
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
│   ├── ch3/                   # 第三章圖表目錄（完成後須附 CHART_GUIDE.md）
│   └── ch4/                   # 第四章圖表目錄（完成後須附 CHART_GUIDE.md）
├── data/                      # 規格文件與組員原始資料（可依章節建立子目錄）
├── scripts/ingest.py          # 建立／更新索引
├── tests/test_core.py         # 單元測試（11 項）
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

## 4. 快速開始 Quick Start

### 4.1 前置需求

安裝 Python 3.11、Git，並準備可使用 OpenAI API 的金鑰及網路連線。ChatGPT 訂閱不包含 API 額度。以下指令均在包含 `requirements.txt` 的 repo 根目錄執行。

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

### 4.3 設定 API

編輯 `.env`：

```dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
```

替換金鑰占位符，不要提交 `.env` 或在群組中分享金鑰。模型可依 API 帳戶可用性調整；更換 Embedding 模型後必須重新建立索引。

### 4.4 建立知識庫索引

目前 `knowledge/ch2/` 已內建 4 份正式文件（`draft: false`），可直接建立索引；若要新增第三、四章或跨章節文件，請將正式 Markdown 或文字型 PDF 放入對應的 `knowledge/` 子目錄，並將 `draft` 改為 `false` 或移除該欄位（各目錄內建的 `template.md` 為草稿，不會被索引）。

```bash
python -m scripts.ingest
```

索引保存在 `storage/chroma/`。每次執行會重新向量化目前文件並移除已不存在的舊 chunk，可能產生 API 費用。不要同時執行多個 ingestion；建議先停止後端再更新索引。

> **從舊版 v0.1 升級提醒**：v0.2 將向量庫篩選欄位由 `country` 改為 `chapter`。若本機已存在舊版 `storage/chroma/`，請先刪除該資料夾後再重新執行 `python -m scripts.ingest`，避免分章檢索找不到資料。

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

**Offline ingestion**：讀取 Markdown/PDF → 擷取 metadata（PDF 保留頁碼，章節依目錄判定）→ 以 1200 字元切割、200 字元重疊 → OpenAI Embedding → ChromaDB。

**Online retrieval**：問題向量化 → cosine distance 向量搜尋（預設 top 5）→ 將證據及問題交給 LLM → 檢查回答中的 `[S1]` 等引用編號 → 回傳被引用的來源與其 `chart_ids`。

目前章節篩選由 UI 或 API 指定，尚未實作自動章節辨識、BM25、reranking 或 NLI。聊天介面會保留畫面中的對話，但每次 API 請求只傳送當前問題，尚未提供多輪對話上下文。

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

在 Swagger 的 `/api/chat` 使用以下 request body：

```json
{"question":"臺灣周邊海域的海溫變遷與海洋酸化趨勢為何？","chapter":"ch2"}
```

`question` 長度為 1–4000 字元；`chapter` 可為 `ch2`、`ch3`、`ch4`、`global` 或 `null`（全部章節）。回傳格式示意：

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

現有 11 項單元測試涵蓋 chunking、文件草稿排除與第二章 4 份文件／圖表連結驗證、Registry 回傳型別、`d3-html` 載入與預設高度、草稿／示意圖表排除、重複 ID 阻擋、路徑穿越檢查、不支援格式檢查、`plotly-json` 向下相容，以及後端 `/api/charts` 與 `/api/charts/{chart_id}`（含 `404`）端點；端到端問答與圖表渲染仍需搭配實際索引驗證。

每次整合前建議確認：

- [ ] 正式 Markdown / PDF 有可追溯報告頁碼與來源，且已重新索引。
- [ ] 圖表（`plotly-json` 或 `d3-html`）可正常讀取與渲染、ID 唯一、資料單位與期間正確。
- [ ] 已同步建立／更新 `visualizations/<chapter>/CHART_GUIDE.md`（含動態圖表操作說明、對應視覺化理論依據與設計取捨）。
- [ ] `/health`、`/api/charts` 正常回應。
- [ ] `/api/chat` 能回傳有效引用，人工核對回答與原文一致。
- [ ] 聊天介面能顯示對應圖表；缺少證據時不應捏造數字。
- [ ] Git 未包含金鑰、向量索引或不必要的大型檔案。

## 11. 常見問題 Troubleshooting

| 問題 | 檢查方式 |
| --- | --- |
| ModuleNotFoundError | 確認虛擬環境已啟用並安裝 requirements |
| API 401 / 429 | 檢查金鑰、模型權限、額度及速率限制 |
| 知識庫沒有足夠資料 | 確認文件非草稿、PDF 有文字層、已 ingestion、章節選擇正確 |
| 圖表未顯示 | 檢查 metadata、entrypoint、draft/demo、chart_ids 與回答引用 |
| Duplicate chart id | 修改重複 ID 並同步 Markdown，再重新索引 |
| 前端無法連線 | 確認後端已啟動且 8000 port 可用 |
| 修改文件後回答仍舊 | 停止後端，重新 ingestion，再啟動後端 |
| 從 v0.1 升級後選章節查無資料 | 刪除舊版 `storage/chroma/` 後重新執行 `python -m scripts.ingest` |

## 12. 目前限制與 Roadmap

v0.2 已完成 `d3-html` 與 `plotly-json` 雙格式圖表平台架構、分章（`ch2`/`ch3`/`ch4`）檢索結構，以及**第二章（臺灣氣候變遷分析）**正式知識庫與 4 組 D3.js 互動圖表；第三章（未來推估）與第四章（領域衝擊）正式資料尚待補齊。本系統目前仍為本機開發版本，不含身份驗證或正式部署設定；向量搜尋尚未加入相關性門檻，引用編號檢查亦不等於完整事實驗證。OpenAI 端到端測試需有效金鑰，請勿直接公開部署，也不要將敏感或未授權文件送入 API。

版本進度與後續規劃：

- **v0.1**（已完成）：基礎 RAG 骨架、FastAPI、Streamlit 與 `plotly-json` 圖表註冊。
- **v0.2**（進行中）：✅ 平台擴充支援自包含 `d3-html` 圖表、✅ 分章架構重構與第二章正式知識庫及 4 組互動圖表；⏳ 第三章（未來推估）與第四章（領域衝擊）知識庫及圖表。
- **v0.3**（規劃中）：Hybrid Search / Reranking 與相關性門檻。
- **v0.4**（規劃中）：引用與 Faithfulness 評估。
- **v0.5**（規劃中）：跨章節（現象 → 推估 → 衝擊）串聯分析與比較介面。
- **v1.0**（規劃中）：系統評估與期末展示。
