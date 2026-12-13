# OceanClimate RAG

> 海洋氣候研究、資料視覺化與 RAG 報告生成系統｜四人課程專題｜v0.1 Starter

## 0. 組員必讀：我要交什麼？

四位成員皆負責海洋資料研究、研究 Markdown 與視覺化；RAG 負責人另外維護核心系統及後續報告生成。研究主題由小組自行協調，不固定一人一國。每份研究以可追溯、可重現、可供 RAG 檢索為目標。

| 檔案 | 小組交付要求 | 放置位置 |
|---|---|---|
| 研究 Markdown | 必交，每個研究成果至少一份 | `knowledge/<country>/<topic>.md` |
| `metadata.json` | 每張圖必交 | `visualizations/<country>/<chart_id>/` |
| `figure.json` | 每張圖必交，Plotly JSON | 同上 |
| `data.csv` | 每張圖必交；若資料過大或授權限制，改附資料取得與處理說明 | 同上 |
| `chart.py` | 建議提供；若用 notebook 或其他工具，提供重現方法 | 同上 |
| 原始 PDF | 選交，須確認授權且具有文字層 | `knowledge/<country>/` |

`<country>` 只能使用 `taiwan`、`maldives`、`netherlands`、`global`；跨國研究可放 `global`，並在正文寫清楚涵蓋區域。這是現有程式的國家分類，不是人員分工。`<topic>` 和 `<chart_id>` 請使用英文小寫與底線；圖表 ID 全專案唯一。

### 一份研究成果的完整範例

```text
knowledge/taiwan/ocean_warming.md
visualizations/taiwan/taiwan_sst_trend/
├── metadata.json
├── figure.json
├── data.csv
└── chart.py
```

先看 [Markdown 規格](#6-組員如何新增-markdown--pdf) 與 [圖表規格](#7-組員如何新增視覺化圖表)，完成後依第 9 節提交 PR。沒有正式資料前請保持草稿標記，不要填入虛構觀測值。

## 1. 專案介紹 Overview

OceanClimate RAG 結合 Retrieval-Augmented Generation（RAG）與資料視覺化，讓使用者以自然語言探索全球暖化對海洋環境的影響。系統從 Markdown 與 PDF 知識庫檢索相關證據，透過大型語言模型生成繁體中文回答，附上文件引用，並展示與引用文件關聯的 Plotly 圖表。

目前程式支援台灣、馬爾地夫、荷蘭與全球資料。研究主題可包含海洋暖化、海平面上升、海洋酸化及海洋生態；實際題目由小組確認。最終目標是將四位成員的研究與圖表整合成有證據與引用的研究報告。目前 v0.1 僅支援問答與相關圖表展示，分章報告生成及匯出尚未實作。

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

Windows CMD（命令提示字元）：

```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
copy .env.example .env
```

若 `py -3.11 --version` 失敗，先安裝 Python 3.11。已存在 `.env` 時不要覆蓋。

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

### 6.1 Markdown 檔案範本

檔案：`knowledge/taiwan/ocean_warming.md`。使用 UTF-8，第一行必須是 `---`，YAML 欄位使用空格縮排。以下為草稿範本，不含真實研究數據。

```markdown
---
draft: true
title: "台灣周邊海域海表溫度研究"
country: taiwan
source: "填入原始資料集或文獻名稱"
source_url: "填入原始網址"
year: null
topics:
  - ocean_warming
  - sea_surface_temperature
chart_ids:
  - taiwan_sst_trend
---

# 台灣周邊海域海表溫度研究

## 研究問題與背景
說明研究問題、地區及科學背景。

## 資料來源
列出機構、資料集名稱、版本、網址、取得日期、觀測期間及空間範圍。

## 研究方法
說明資料清理、缺值處理、平均方式、單位、基準期及計算方法。

## 研究結果
填入實際計算結果；每個數值附期間、單位、地區及來源。

## 圖表分析：taiwan_sst_trend
說明 X/Y 軸、趨勢、重要數值、變化幅度、資料限制及可支持的結論。

## 研究限制
說明缺值、不確定性、地區差異及不能推論的事項。

## 結論
根據上述證據回答研究問題。

## References
列出作者或機構、年份、標題、網址或 DOI、頁碼（如適用）。
```

### 6.2 Metadata 欄位規格

| 欄位 | 型別 | 小組要求 / 程式行為 |
|---|---|---|
| `draft` | boolean | 草稿 true；完成後 false；true 時不索引 |
| `title` | string | 必填，明確研究標題 |
| `country` | string | 必填，須與資料夾一致；程式以資料夾為準 |
| `source` | string | 必填，主要原始來源 |
| `source_url` | string | 必填，可追溯網址或 DOI |
| `year` | integer / null | 出版年，不知道填 null；觀測期間另寫正文 |
| `topics` | list of strings | 必填，統一英文標籤；目前不作檢索篩選 |
| `chart_ids` | list of strings | 必填，無圖填 `[]`；有圖須與圖表 ID 完全一致 |

建議標籤：`ocean_warming`、`sea_surface_temperature`、`ocean_heat_content`、`sea_level_rise`、`ocean_acidification`、`marine_heatwaves`、`coral_bleaching`、`marine_ecosystem`。多來源請在 References 與相關段落逐一註明，不要只列一個總網址。

### 6.3 為 RAG 撰寫研究內容

- 每個小節聚焦一個問題；避免只有圖片、表格或網址而沒有文字說明。
- 圖表的主要發現必須寫進 Markdown，因為目前 RAG 不會讀取 CSV 或分析 figure.json 的數值。
- 將數字、單位、期間、區域及來源放在同一段；避免切割後失去上下文。
- 區分觀測、模型推估及研究者解釋；比較時確認基準期、指標與地理範圍一致。
- `draft: false` 前移除所有占位文字；不得把示意數據當成真實研究。

PDF 可直接放入國家目錄，系統逐頁抽取文字。PDF 不會自動取得 Markdown 的來源欄位或 chart_ids；請另寫 Markdown 連結圖表。掃描版需先轉成可搜尋文字。請確認來源授權及 API 傳輸許可。

## 7. 組員如何新增視覺化圖表

### 7.1 每張圖一個資料夾

```text
visualizations/taiwan/taiwan_sst_trend/
├── metadata.json
├── figure.json
├── data.csv
└── chart.py
```

### 7.2 metadata.json（必交）

```json
{
  "id": "taiwan_sst_trend",
  "title": "台灣周邊海域海表溫度趨勢",
  "country": "taiwan",
  "topics": ["ocean_warming", "sea_surface_temperature"],
  "description": "填入圖表用途與涵蓋範圍",
  "format": "plotly-json",
  "entrypoint": "figure.json",
  "source": "填入資料集名稱",
  "source_url": "填入原始網址",
  "unit": "°C",
  "period": "填入實際觀測期間",
  "region": "填入實際研究區域",
  "baseline": null,
  "draft": true
}
```

| 欄位 | 規格 |
|---|---|
| `id` | 全 repo 唯一，與資料夾及 Markdown chart_ids 一致 |
| `format` | 固定 `plotly-json` |
| `entrypoint` | 固定 `figure.json`（現有程式也允許同資料夾內其他有效相對路徑） |
| `title`, `country`, `topics`, `description` | 標題、國家、主題、圖表描述 |
| `source`, `source_url` | 真實資料來源與網址 |
| `unit`, `period`, `region`, `baseline` | 單位、期間、區域、基準期；不適用基準期填 null |
| `draft` | JSON boolean，完成後改 false |

JSON 不允許註解、尾端逗號或 Python 的 True/False。程式目前只強制檢查 ID、format、entrypoint 及草稿狀態，其餘為小組研究品質規範。

### 7.3 data.csv（圖表資料）

UTF-8、第一列欄位名稱、每列一筆觀測；數字欄不加單位文字，缺值留空並在研究方法說明。欄位依圖表需求設計，不強制所有主題使用相同欄位。例如 SST 年度圖使用 `year,sst`，海平面可用 `year,sea_level_mm`。請勿將不同單位混在同一欄。大型資料或受限資料可改提供 `data_source.md`，記錄下載網址、版本、篩選條件、處理步驟及授權，並在 PR 說明。

### 7.4 chart.py 與 figure.json

以下程式以組員自行準備的真實 `data.csv`（year、sst 欄位）產生圖表，不提供虛構資料。

```python
from pathlib import Path
import pandas as pd
import plotly.express as px

root = Path(__file__).resolve().parent
df = pd.read_csv(root / "data.csv").sort_values("year")
fig = px.line(df, x="year", y="sst",
              title="Sea Surface Temperature",
              labels={"year": "Year", "sst": "SST (°C)"})
fig.write_json(root / "figure.json")
```

從 repo 根目錄執行：

```cmd
python visualizations/taiwan/taiwan_sst_trend/chart.py
```

請在正式圖表補上來源、期間及區域。其他工具製作的圖表也需轉成有效 Plotly JSON 才能在 v0.1 顯示。HTML、PNG、Python 腳本本身不能取代 figure.json；系統不會執行組員的程式。

### 7.5 將圖表與研究連結

Markdown 的 `chart_ids: [taiwan_sst_trend]` 必須與 metadata.json 的 `id` 一致。完成後將兩份 metadata 的 draft 改為 false。RAG 只有在回答引用該文件時才會顯示其已註冊圖表；不是直接讀取圖表分析。Markdown 改動後需重新 ingestion，只有圖表檔案改動則不需重新向量化。

### 7.6 本機檢查（不需要 OpenAI Key）

在 repo 根目錄、安裝 requirements 後執行：

```cmd
python -m json.tool visualizations/taiwan/taiwan_sst_trend/metadata.json
python -c "from visualizations.registry import catalog, render; print(list(catalog())); render('taiwan_sst_trend')"
```

第二行需要正式圖表（draft false）與正確 ID；其他主題請替換路徑和 ID。若出錯先修正，不要提交壞掉的 metadata，因為 Registry 掃描全 repo。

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

四位成員都提交研究 Markdown、資料與圖表；RAG 負責人額外維護 `rag/`、`backend/`、`app.py`、`scripts/` 與整合測試。研究題目與分支名稱由小組確認，例如 `feature/ocean-warming`、`feature/sea-level-rise`，不固定一人一國。

```cmd
git switch main
git pull origin main
git switch -c feature/ocean-warming
```

完成上述台灣 SST 範例對應的正式研究後，僅加入自己的檔案：

```cmd
git add knowledge/taiwan/ocean_warming.md visualizations/taiwan/taiwan_sst_trend/
git diff --cached
git commit -m "research: add Taiwan SST analysis and chart"
git push -u origin feature/ocean-warming
```

其他研究請替換分支、路徑及 commit 訊息。已有分支使用 `git switch`，不要重建。到 GitHub 建立 Pull Request，填寫以下資訊：

```markdown
## 研究主題與國家
## 新增 / 修改的檔案
## 原始資料來源與授權
## 圖表 ID 與主要發現
## 研究限制
## 驗收結果
- [ ] Markdown YAML 正確，無占位文字
- [ ] 圖表 ID 唯一且與 Markdown 相符
- [ ] Plotly JSON 可載入，數值與資料一致
- [ ] CSV 或資料重現說明已附上
- [ ] 無 API Key、私人資料或未經協調的大型檔案
```

RAG 負責人審查 PR、合併後重新 ingestion，測試相關問題是否回傳正確引用及圖表。不要直接提交 `.env`、`.venv/`、`storage/`。舊版 CONTRIBUTING.md 如與本 README 的研究分工不同，以本次小組確認後的規格為準。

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

## 13. 研究報告生成（後續開發）

預計流程：研究問題 → 報告大綱 → 分章檢索 → 證據與圖表配對 → 章節生成 → 引用及數值核對 → 報告組裝與匯出。現階段請先用聊天介面測試各研究主題，確認文件與圖表可以共同回傳。自動多章報告、跨主題完整覆蓋、PDF 匯出均尚未實作；不需等待這些功能才開始提交研究成果。
