# 組員協作規範
各國組員修改 knowledge/<country>/、visualizations/<country>/、data/<country>/。使用 feature/taiwan、feature/maldives、feature/netherlands 分支與 PR；RAG 負責人管理 rag/、backend/、app.py。不要提交 .env、storage 或大型原始資料。

## Markdown
複製各國 template.md，改名並填入 title、source、source_url、year、topics、chart_ids，完成後移除 draft。每份文件應對應明確來源，保留單位、地區、期間、基準期及觀測/預測區別。PDF 放在相應國家目錄，引用保留頁碼。

## 圖表
每張圖表放在 visualizations/<country>/<chart_id>/。用 Plotly 的 fig.write_json('figure.json') 匯出；原始 chart.py 與 CSV 可一併提交供重現，但主程式不執行組員 Python 程式。metadata.json 範例：
```json
{"id":"taiwan_sst","title":"台灣海表溫度","country":"taiwan","topics":["sea_surface_temperature"],"format":"plotly-json","entrypoint":"figure.json","source":"填入來源","source_url":"填入網址","unit":"°C"}
```
ID 全 repo 唯一，並在相關 Markdown 的 chart_ids 加入相同 ID。圖表本身須標示來源、單位、期間與基準期。示意資料標記 demo:true，不會載入。新增圖表不必修改 registry。重新索引後由引用文件關聯圖表。
