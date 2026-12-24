# OceanClimate RAG 架構擴充規格：支援 D3.js 互動式圖表（`d3-html`）

本文件提供給 **RAG 骨架負責人（`feature/rag` 分支）** 依據修改，目標是在**不破壞現有 `plotly-json` 流程與其他組員成果**的前提下，讓 `oceanclimate-rag` 原生支援以 D3.js 實作的自包含互動圖表（`d3-html`）。

## 1. 修改目標與設計原則

* **向下相容**：保留既有的 `plotly-json` 載入與 `st.plotly_chart()` 渲染機制，確保使用 Plotly 的組員無須改動任何檔案。
* **安全性一致**：延續原架構「主程式不執行組員 Python 腳本」原則，僅讀取圖表目錄內靜態的 `index.html`（並檢查路徑不可跳脫圖表目錄）。
* **零外部相依**：組員提交的 D3.js `index.html` 採單檔自包含設計（資料直接內嵌於 `<script>`，同時於同目錄保留 `data.json`/`data.csv` 供重現），避免 Streamlit `components.html()` 的 `srcdoc` iframe 無法透過相對路徑 `fetch()` 讀取本地資料。
* **最小改動範圍**：僅需修改 4 個核心檔案與 2 份說明文件，不動向量索引（ChromaDB）與 RAG 檢索邏輯（`rag/`）。

## 2. 影響檔案清單

| 檔案路徑 | 修改內容摘要 |
| --- | --- |
| `visualizations/registry.py` | 擴充白名單格式支援 `d3-html`，新增 `render_asset(chart_id)` 統一回傳格式與內容 |
| `backend/main.py` | 更新 `/api/charts/{chart_id}` 回傳結構，附帶 `format` 與 `height` 欄位供前端分流 |
| `app.py` | 依 `format` 分流渲染：`plotly-json` 用 `st.plotly_chart`，`d3-html` 用 `components.html` |
| `tests/test_core.py` | 新增 `d3-html` 註冊、草稿排除、重複 ID 與路徑安全測試 |
| `CONTRIBUTING.md` / `README.md` | 補充 `d3-html` 圖表目錄結構與 `metadata.json` 規範 |

## 3. 新版 `metadata.json` 契約規範

`visualizations/<country>/<chart_id>/metadata.json` 新增 `d3-html` 格式與選用欄位 `height`：

```json
{
  "id": "taiwan_sea_level_vlm",
  "title": "臺灣沿海 19 個潮位站海平面上升與地層變動（1993–2015）",
  "country": "taiwan",
  "topics": ["sea_level_rise", "land_subsidence"],
  "format": "d3-html",
  "entrypoint": "index.html",
  "height": 580,
  "source": "國家氣候變遷科學報告 2024 第二章表 2.5.1（摘自 Lan et al., 2017）",
  "source_url": "https://tccip.ncdr.nat.gov.tw/",
  "unit": "mm/yr",
  "draft": false
}
```

| 欄位 | 必要性 | 說明 |
| --- | --- | --- |
| `id` | 必要 | 全 repo 唯一識別碼，須與 `knowledge/` 中 Markdown 的 `chart_ids` 一致 |
| `format` | 必要 | 允許值：`"plotly-json"` 或 `"d3-html"` |
| `entrypoint` | 必要 | 同目錄內檔案名稱（如 `"figure.json"` 或 `"index.html"`） |
| `height` | 選用 | 僅供 `d3-html` 使用，控制 Streamlit iframe 高度（px），預設 `560` |
| `draft` / `demo` | 選用 | 若為 `true` 則跳過載入 |

## 4. 逐檔修改實作參考

### 4.1 `visualizations/registry.py`

保留既有 `render(chart_id)` 以相容現有呼叫，並新增 `render_asset(chart_id)` 統一處理 `plotly-json` 與 `d3-html`。

```python
import json
from pathlib import Path
from rag.config import ROOT

SUPPORTED_FORMATS = ('plotly-json', 'd3-html')
DEFAULT_D3_HEIGHT = 560

def catalog():
    result = {}
    for p in sorted((ROOT / 'visualizations').rglob('metadata.json')):
        m = json.loads(p.read_text(encoding='utf-8'))
        if m.get('demo') or m.get('draft'):
            continue
        key = m['id']
        if key in result:
            raise ValueError(f'Duplicate chart id: {key}')
        fmt = m.get('format')
        if fmt not in SUPPORTED_FORMATS:
            raise ValueError(f'Unsupported chart format ({fmt}): {key}')
        asset = (p.parent / m['entrypoint']).resolve()
        if not asset.is_relative_to(p.parent.resolve()) or not asset.is_file():
            raise ValueError(f'Invalid chart asset: {key}')
        result[key] = dict(m, path=str(asset))
    return result

def render(chart_id):
    """向下相容：僅用於 plotly-json 圖表，回傳 Plotly Figure 物件。"""
    import plotly.io as pio
    meta = catalog()[chart_id]
    if meta['format'] != 'plotly-json':
        raise ValueError(f'Chart {chart_id} is {meta["format"]}, use render_asset() instead')
    return pio.read_json(meta['path'])

def render_asset(chart_id):
    """統一回傳給 FastAPI 的圖表酬載（支援 plotly-json 與 d3-html）。"""
    meta = catalog()[chart_id]
    fmt = meta['format']
    path = Path(meta['path'])
    if fmt == 'plotly-json':
        import plotly.io as pio
        fig = pio.read_json(str(path))
        return {
            'id': chart_id,
            'title': meta.get('title', chart_id),
            'format': 'plotly-json',
            'figure': json.loads(fig.to_json()),
        }
    if fmt == 'd3-html':
        return {
            'id': chart_id,
            'title': meta.get('title', chart_id),
            'format': 'd3-html',
            'height': int(meta.get('height', DEFAULT_D3_HEIGHT)),
            'html': path.read_text(encoding='utf-8'),
        }
    raise ValueError(f'Unsupported chart format ({fmt}): {chart_id}')
```

### 4.2 `backend/main.py`

將 `/api/charts/{chart_id}` 改為呼叫 `render_asset(chart_id)`。

```python
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from rag.pipeline import ask
from visualizations.registry import catalog, render_asset

app = FastAPI(title='OceanClimate RAG', version='0.2.0')

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    country: Literal['taiwan', 'maldives', 'netherlands', 'global'] | None = None

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/api/chat')
def chat(q: Query):
    return ask(q.question, q.country)

@app.get('/api/charts')
def charts():
    return [{k: v for k, v in m.items() if k != 'path'} for m in catalog().values()]

@app.get('/api/charts/{chart_id}')
def chart(chart_id: str):
    if chart_id not in catalog():
        raise HTTPException(404, 'Unknown chart')
    return render_asset(chart_id)
```

### 4.3 `app.py`

引入 `streamlit.components.v1 as components`，依後端回傳的 `format` 欄位分流渲染。同時相容舊版裸 Plotly JSON（無 `format` 鍵時視為 `plotly-json`）。

```python
import os
import json
import requests
import streamlit as st
import streamlit.components.v1 as components
import plotly.io as pio

st.set_page_config(page_title='OceanClimate RAG', layout='wide')
st.title('OceanClimate RAG')
base = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000')
country = st.sidebar.selectbox('國家', ['all', 'taiwan', 'maldives', 'netherlands', 'global'])

if 'messages' not in st.session_state:
    st.session_state.messages = []

def render_chart(payload):
    fmt = payload.get('format', 'plotly-json')
    if fmt == 'd3-html':
        components.html(
            payload['html'],
            height=int(payload.get('height', 560)),
            scrolling=False,
        )
    else:
        fig_json = payload.get('figure', payload)
        st.plotly_chart(pio.from_json(json.dumps(fig_json)), use_container_width=True)

def show(result):
    st.markdown(result['answer'])
    with st.expander('檢索來源'):
        for s in result['sources']:
            st.write(s['id'], s['document'], s.get('page', ''), s.get('source_url', ''))
            st.text(s['text'])
    for cid in result['chart_ids']:
        r = requests.get(f'{base}/api/charts/{cid}', timeout=30)
        r.raise_for_status()
        render_chart(r.json())

for q, result in st.session_state.messages:
    with st.chat_message('user'):
        st.write(q)
    with st.chat_message('assistant'):
        try:
            show(result)
        except Exception as e:
            st.error(str(e))

if q := st.chat_input('詢問海洋氣候問題'):
    with st.chat_message('user'):
        st.write(q)
    with st.chat_message('assistant'):
        try:
            with st.spinner('檢索與生成中'):
                r = requests.post(
                    base + '/api/chat',
                    json={'question': q, 'country': None if country == 'all' else country},
                    timeout=120,
                )
                r.raise_for_status()
                result = r.json()
            st.session_state.messages.append((q, result))
            show(result)
        except Exception as e:
            st.error(f'請確認後端及 API 設定：{e}')
```

### 4.4 `tests/test_core.py`

建議補上針對 `d3-html` 的單元測試，確認 Registry 讀取與格式分流正確：

```python
import json
from rag.chunker import chunks
from rag.loader import load_documents
from visualizations import registry

def test_chunks():
    assert list(chunks('abcdefghij', 5, 2)) == ['abcde', 'defgh', 'ghij']

def test_drafts_excluded():
    assert all(not m.get('draft') for _, m in load_documents())

def test_catalog():
    assert isinstance(registry.catalog(), dict)

def test_d3_html_asset_loading(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'taiwan' / 'sample_d3'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'index.html').write_text('<div>D3 Test</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'sample_d3',
        'title': 'Sample D3',
        'country': 'taiwan',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'height': 480,
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    cat = registry.catalog()
    assert 'sample_d3' in cat
    payload = registry.render_asset('sample_d3')
    assert payload['format'] == 'd3-html'
    assert payload['height'] == 480
    assert 'D3 Test' in payload['html']
```

## 5. `CONTRIBUTING.md` 與 `README.md` 建議補充

在 `CONTRIBUTING.md` 的「圖表」章節補充以下說明：

* 圖表支援兩種格式：`plotly-json`（匯出 `figure.json`）與 `d3-html`（單檔自包含 `index.html`）。
* 使用 `d3-html` 時，須在 `metadata.json` 設定 `"format": "d3-html"`、`"entrypoint": "index.html"` 與建議 `"height"`（px）；`index.html` 內須直接內嵌資料以避免 iframe 跨來源讀取失敗，並於同目錄保留 `data.json` 或 `data.csv` 供資料追溯。

## 6. 整合與驗收檢查表

* \[ \] 在 `feature/rag` 分支完成上述 4 檔修改並執行 `python -m pytest -q` 全數通過。
* \[ \] 啟動 `uvicorn backend.main:app --reload`，確認 `GET /api/charts` 正常列出 `d3-html` 圖表 metadata。
* \[ \] 確認 `GET /api/charts/<chart_id>` 對 `d3-html` 回傳含 `format: "d3-html"`、`height`、`html` 的 JSON；未知 ID 仍回傳 `404`。
* \[ \] 啟動 `streamlit run app.py`，提問觸發綁定 `d3-html` 的知識文件後，確認聊天回答下方正確渲染 D3.js 互動圖表且無水平捲軸或截斷。
* \[ \] 合併 PR 至 `main` 後，通知 `feature/taiwan` 等各國分支執行 `git pull origin main` 同步。