# OceanClimate RAG

> 全球暖化與海洋環境影響分析系統｜四人課程專題｜v0.1 Starter

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Version](https://img.shields.io/badge/version-0.1-orange)

## 1. 專案介紹 Overview

OceanClimate RAG 結合 Retrieval-Augmented Generation（RAG）與資料視覺化，讓使用者以自然語言探索全球暖化對海洋環境的影響。系統從 Markdown 與 PDF 知識庫檢索相關證據，透過大型語言模型生成繁體中文回答，附上文件引用，並展示與引用文件關聯的 Plotly 圖表。

研究範圍包含台灣（海洋暖化、珊瑚白化）、馬爾地夫（海平面上升、島嶼風險）及荷蘭（海岸洪水與適應策略）。上述為預定研究方向，並非內建的研究結果；目前需要組員提供正式資料。

設計目標是讓 RAG 與各國圖表能平行開發：組員只需依規範提交文件與圖表，不必修改核心 RAG 程式。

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
    F[metadata.json + figure.json] --> G
    G --> API
    API --> UI
```

| 技術 | 用途 |
| --- | --- |
| Python 3.11 | 建議開發環境 |
| Streamlit | 聊天介面、來源及圖表顯示 |
| FastAPI | RAG 與圖表 API |
| OpenAI API | Embedding 與回答生成 |
| ChromaDB | 本機持久化向量索引 |
| PyYAML / pypdf | Markdown metadata 與 PDF 文字解析 |
| Plotly | 互動式圖表 |
| pytest | 基礎單元測試 |

## 3. Repository 結構

```text
oceanclimate-rag/
├── app.py                     # Streamlit 前端
├── backend/
│   └── main.py                # FastAPI endpoints
├── rag/
│   ├── config.py              # 路徑、模型及環境設定
│   ├── loader.py              # Markdown / PDF 讀取
│   ├── chunker.py             # 文字切割
│   ├── vector_store.py        # Embedding、索引、檢索
│   └── pipeline.py            # 回答生成、引用與圖表配對
├── knowledge/
│   ├── taiwan/                # 台灣文件
│   ├── maldives/              # 馬爾地夫文件
│   ├── netherlands/           # 荷蘭文件
│   └── global/                # 全球通用文件
├── visualizations/
│   ├── registry.py            # 自動發現與載入圖表
│   ├── taiwan/
│   ├── maldives/
│   └── netherlands/
├── data/                      # 組員原始資料（可自行新增國家子目錄）
├── scripts/ingest.py          # 建立／更新索引
├── tests/test_core.py          # 基礎測試
├── storage/                   # 執行後產生，不提交 Git
├── .env.example               # 環境設定範本
├── .gitignore
├── requirements.txt
├── CONTRIBUTING.md             # 協作規範
└── README.md
```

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

### 4.4 加入知識文件並建立索引

先將至少一份有正式來源的 Markdown 或文字型 PDF 放入對應的 `knowledge/` 國家目錄。內建 `template.md` 是草稿，不會被索引。完成文件後將 `draft` 改為 `false` 或移除該欄位。

```bash
python -m scripts.ingest
```

索引保存在 `storage/chroma/`。每次執行會重新向量化目前文件並移除已不存在的舊 chunk，可能產生 API 費用。不要同時執行多個 ingestion；建議先停止後端再更新索引。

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

在聊天介面選擇國家並輸入問題，例如「台灣海洋暖化對珊瑚礁有哪些影響？」。回答內容取決於實際索引的文件。`all` 表示不限制國家；選擇特定國家時會同時檢索該國與 `global` 文件。

## 5. RAG 核心流程

**Offline ingestion**：讀取 Markdown/PDF → 擷取 metadata（PDF 保留頁碼）→ 以 1200 字元切割、200 字元重疊 → OpenAI Embedding → ChromaDB。

**Online retrieval**：問題向量化 → cosine distance 向量搜尋（預設 top 5）→ 將證據及問題交給 LLM → 檢查回答中的 `[S1]` 等引用編號 → 回傳被引用的來源與其 `chart_ids`。

目前國家篩選由 UI 或 API 指定，尚未實作自動國家辨識、BM25、reranking 或 NLI。聊天介面會保留畫面中的對話，但每次 API 請求只傳送當前問題，尚未提供多輪對話上下文。

## 6. 組員如何新增 Markdown / PDF

以台灣為例，複製 `knowledge/taiwan/template.md` 並改名為 `ocean_warming.md`。

```markdown
---
draft: true
title: 台灣海洋暖化
country: taiwan
source: '填入正式研究名稱'
source_url: '填入原始來源網址'
year: null
topics:
  - ocean_warming
  - sea_surface_temperature
chart_ids:
  - taiwan_sst
---

# 研究背景
填入有科學證據支持的背景。

## 主要發現
填入原始研究的數值、期間、單位與研究區域。

## 海洋環境影響
整理研究結果與限制。

## References
列出完整來源與必要頁碼。
```

| 欄位 | 說明 |
| --- | --- |
| `draft` / `demo` | true 時跳過索引；正式完成後改為 false 或移除 |
| `title` | 文件標題 |
| `country` | 方便閱讀；程式實際依 knowledge 下第一層目錄判定 |
| `source`, `source_url`, `year` | 研究名稱、網址、出版年（未知可留 null） |
| `topics` | 主題標籤，目前保留於 metadata，未用於檢索過濾 |
| `chart_ids` | 對應圖表 ID 清單，須與圖表 metadata 一致 |

PDF 可直接放入對應目錄，系統逐頁抽取文字。掃描版 PDF 需先轉成可搜尋文字；PDF 本身不會自動取得 Markdown 的來源欄位或圖表 ID，可另寫有引用的 Markdown 連結圖表。

資料完成後重新執行 `python -m scripts.ingest`。請保留原始來源、觀測區域、期間、單位、基準期，並區分歷史觀測與未來預測。

## 7. 組員如何新增視覺化圖表

每張圖表使用獨立目錄，例如：

```text
visualizations/taiwan/taiwan_sst/
├── metadata.json    # 必要
├── figure.json      # 必要
├── chart.py         # 選用：供重現圖表
└── data.csv         # 選用：原始資料
```

`metadata.json` 範本（先標記草稿，正式資料完成後改為 false）：

```json
{
  "id": "taiwan_sst",
  "title": "台灣海表溫度變化",
  "country": "taiwan",
  "topics": ["sea_surface_temperature"],
  "format": "plotly-json",
  "entrypoint": "figure.json",
  "source": "填入正式資料來源",
  "source_url": "填入原始網址",
  "unit": "°C",
  "draft": true
}
```

以下為組員可自行建立的 `chart.py` 範例（需自行提供真實 `data.csv`，包含 `year`、`sst` 欄位）：

```python
from pathlib import Path
import pandas as pd
import plotly.express as px

root = Path(__file__).resolve().parent
df = pd.read_csv(root / "data.csv").sort_values("year")
fig = px.line(df, x="year", y="sst", labels={"year": "Year", "sst": "SST (°C)"})
# 正式圖表請補上研究區域、來源、期間與適用的基準期。
fig.write_json(root / "figure.json")
```

從 repo 根目錄執行 `python visualizations/taiwan/taiwan_sst/chart.py`。確認圖表正確後移除 metadata 的草稿標記，並在相關 Markdown 的 `chart_ids` 加入 `taiwan_sst`，重新索引文件。

Registry 會遞迴尋找 `metadata.json`，要求 ID 全 repo 唯一、格式為 `plotly-json`、entrypoint 指向同一圖表目錄內存在的檔案。`demo: true` 或 `draft: true` 的圖表不會載入。主程式不執行組員的 Python 程式，也不支援直接載入 HTML 或 PNG。若只有圖表更新而 Markdown 不變，不必重新向量化。

圖表只有在相關文件被回答引用且 ID 存在於 Registry 時才會隨回答顯示；不是所有檢索到的圖表都會展示。

## 8. API 介面

| Method | Endpoint | 功能 |
| --- | --- | --- |
| GET | `/health` | 確認 API 程序可回應（不驗證 OpenAI 或索引） |
| POST | `/api/chat` | 檢索、回答、引用及圖表 ID |
| GET | `/api/charts` | 可用圖表 metadata 清單 |
| GET | `/api/charts/{chart_id}` | 指定 Plotly Figure JSON；未知 ID 回傳 404 |

在 Swagger 的 `/api/chat` 使用以下 request body：

```json
{"question":"台灣海洋暖化有哪些影響？","country":"taiwan"}
```

`question` 長度為 1–4000 字元；`country` 可為 `taiwan`、`maldives`、`netherlands`、`global` 或 `null`（全部）。回傳格式示意，並非實際科學回答：

```json
{
  "answer": "依據檢索文件整理的回答 [S1]。",
  "sources": [
    {"id":"S1","document":"knowledge/taiwan/ocean_warming.md","country":"taiwan","title":"台灣海洋暖化","text":"被檢索到的原文片段","chart_ids":["taiwan_sst"]}
  ],
  "chart_ids": ["taiwan_sst"]
}
```

實際來源還包含 distance 及文件可用的 metadata，例如 source_url、page。沒有檢索結果或引用編號檢查失敗時，系統會回傳提示與空的 sources、chart_ids。

## 9. 四人協作與 Git Workflow

以下為建議分工，可由小組調整。

| 成員 | 分支 | 負責目錄 |
| --- | --- | --- |
| RAG 負責人 | `feature/rag` | `rag/`, `backend/`, `app.py`, `scripts/`, `tests/` |
| 組員 A | `feature/taiwan` | `knowledge/taiwan/`, `visualizations/taiwan/`, `data/taiwan/` |
| 組員 B | `feature/maldives` | 對應 maldives 目錄 |
| 組員 C | `feature/netherlands` | 對應 netherlands 目錄 |

以組員 A 第一次開發為例：

```bash
git switch main
git pull origin main
git switch -c feature/taiwan
# 新增文件與圖表後：
git add knowledge/taiwan visualizations/taiwan
git commit -m "feat: add Taiwan climate knowledge and charts"
git push -u origin feature/taiwan
```

若另外新增 `data/taiwan/`，也需將該目錄加入 commit。已有分支時使用 `git switch feature/taiwan`，不需再次建立。推送後在 GitHub 開 Pull Request 至 main，由小組檢查資料來源、圖表 ID、檔案格式及測試結果後合併。合併後各自同步 main，RAG 負責人重新索引並驗證回答與圖表。

不要提交 `.env`、`.venv/`、`storage/` 或未經確認的大型資料；大型原始資料應另行協調儲存方式。更多規範見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 10. 測試與驗收

```bash
python -m pytest -q
```

現有三項測試涵蓋 chunking 範例、草稿相關的基本檢查與 Registry 回傳型別；不代表已完整驗證草稿排除或端到端功能。

每次整合前建議確認：

- [ ] 正式 Markdown / PDF 有可追溯來源，且已重新索引。
- [ ] 圖表 JSON 可讀取、ID 唯一、資料單位與期間正確。
- [ ] `/health`、`/api/charts` 正常回應。
- [ ] `/api/chat` 能回傳有效引用，人工核對回答與原文一致。
- [ ] 聊天介面能顯示對應圖表；缺少證據時不應捏造數字。
- [ ] Git 未包含金鑰、向量索引或不必要的大型檔案。

## 11. 常見問題 Troubleshooting

| 問題 | 檢查方式 |
| --- | --- |
| ModuleNotFoundError | 確認虛擬環境已啟用並安裝 requirements |
| API 401 / 429 | 檢查金鑰、模型權限、額度及速率限制 |
| 知識庫沒有足夠資料 | 確認文件非草稿、PDF 有文字層、已 ingestion、國家選擇正確 |
| 圖表未顯示 | 檢查 metadata、entrypoint、draft/demo、chart_ids 與回答引用 |
| Duplicate chart id | 修改重複 ID 並同步 Markdown，再重新索引 |
| 前端無法連線 | 確認後端已啟動且 8000 port 可用 |
| 修改文件後回答仍舊 | 停止後端，重新 ingestion，再啟動後端 |

## 12. 目前限制與 Roadmap

v0.1 為本機開發 starter，尚無正式三國資料、完整科學驗證、身份驗證或正式部署設定。向量搜尋沒有相關性門檻，可能檢索到不相關片段；引用編號檢查不等於事實驗證。OpenAI 端到端測試需有效金鑰及真實文件。請勿直接公開部署，也不要將敏感或未授權文件送入 API。

後續規劃：v0.2 正式知識庫與資料來源整理；v0.3 Hybrid Search / Reranking；v0.4 引用與 Faithfulness 評估；v0.5 三國圖表與比較介面；v1.0 系統評估與期末展示。這些為規劃，並非目前已完成的功能。
