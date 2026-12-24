# 組員協作規範

各章節組員依《國家氣候變遷科學報告 2024》分工，修改對應之 `knowledge/<chapter>/`、`visualizations/<chapter>/`、`data/<chapter>/` 目錄，並使用 `feature/ch2`、`feature/ch3`、`feature/ch4` 分支與 PR；RAG 負責人管理 `rag/`、`backend/`、`app.py`、`scripts/` 與 `tests/`（`feature/rag`）。不要提交 `.env`、`storage/` 或未經確認的大型原始資料。

## Markdown

複製對應章節的 `template.md`（`ch2`、`ch3`、`ch4` 或 `global`），改名並填入 `title`、`chapter`、`source`、`source_url`、`year`、`topics`、`chart_ids`，完成後移除 `draft` 或改為 `false`。每份文件應對應明確報告頁碼與文獻來源，保留單位、研究區域、觀測或推估期間、氣候基準期（如 `1961–1990`），並明確區分歷史觀測（第二章）與未來情境推估（第三章 SSP 情境、第四章衝擊評估）。PDF 放在相應章節目錄，引用保留頁碼。

## 圖表

每張圖表放在 `visualizations/<chapter>/<chart_id>/`，支援兩種格式：`plotly-json`（匯出 `figure.json`）與 `d3-html`（單檔自包含 `index.html`）。

- **`plotly-json`**：用 Plotly 的 `fig.write_json('figure.json')` 匯出；原始 `chart.py` 與 CSV 可一併提交供重現，但主程式不執行組員 Python 程式。`metadata.json` 範例：
```json
{"id":"ch3_temp_projection","title":"臺灣未來氣溫推估","chapter":"ch3","topics":["temperature_projection"],"format":"plotly-json","entrypoint":"figure.json","source":"國家氣候變遷科學報告 2024 第三章","source_url":"https://tccip.ncdr.nat.gov.tw/","unit":"°C"}
```
- **`d3-html`**：在 `metadata.json` 設定 `"format": "d3-html"`、`"entrypoint": "index.html"` 與建議 `"height"`（px，預設 `560`）；`index.html` 內須直接內嵌資料以避免 iframe 跨來源讀取失敗，並於同目錄保留 `data.json` 或 `data.csv` 供資料追溯。`metadata.json` 範例：
```json
{"id":"taiwan_sea_level_vlm","title":"臺灣沿海 19 個潮位站海平面上升與地層變動（1993–2015）","chapter":"ch2","topics":["sea_level_rise","land_subsidence"],"format":"d3-html","entrypoint":"index.html","height":600,"source":"國家氣候變遷科學報告 2024 第二章表 2.5.1","source_url":"https://tccip.ncdr.nat.gov.tw/","unit":"mm/yr","draft":false}
```

ID 全 repo 唯一，並在相關 Markdown 的 `chart_ids` 加入相同 ID。圖表本身須標示來源、單位、期間與基準期。示意資料標記 `demo: true` 或 `draft: true` 不會載入。新增圖表不必修改 registry。重新索引後由引用文件關聯圖表。

## 動態圖表操作與視覺化設計說明（`CHART_GUIDE.md`）

提交各章節圖表 PR 時，請一併建立或更新 `visualizations/<chapter>/CHART_GUIDE.md`（可複製 `visualizations/CHART_GUIDE_TEMPLATE.md`，並參考 `visualizations/ch2/CHART_GUIDE.md` 範例）：

- **互動操作說明**：逐一記錄每張圖表的分頁、按鈕、排序／篩選、動畫與 Hover Tooltip 操作方式。
- **視覺化設計與理論依據**：對照資訊視覺化理論（如 Munzner、Cleveland & McGill、Shneiderman、Tufte、Heer & Robertson、色彩與不確定性編碼）說明視覺編碼選擇與設計取捨（為何不選其他圖表）。
- **跨圖表敘事建議**：補充本章多張圖表在展示或 RAG 問答中的建議閱讀順序。
