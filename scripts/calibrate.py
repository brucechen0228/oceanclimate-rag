"""校準 RAG_MAX_DISTANCE（cosine distance）門檻值的輔助腳本。

使用尚未過濾的 retrieve(q, max_distance=None) 結果，
分別列出至少 8 個相關與 8 個無關問題的最小距離，供使用者依目前使用的 Embedding 模型校準門檻。
"""
import sys
from rag.config import EMBEDDING
from rag.vector_store import has_index, retrieve

RELEVANT_QUESTIONS = [
    '臺灣沿海 1993 到 2015 年的絕對海平面上升速率是多少？',
    '臺灣西南沿海哪些潮位站的地層下陷最嚴重？',
    '臺灣海峽 1998 到 2012 年暖化停滯與 2012 年後的變化為何？',
    '臺灣附近海域的海洋酸化速率與未來碳酸鈣飽和度風險為何？',
    '臺灣 6 個百年測站近 30 年與近 50 年的平均氣溫趨勢是多少？',
    '為什麼臺南與多數測站的日夜溫差呈現縮小趨勢？',
    '臺灣近 50 年夏長冬短有哪些變化？哪個測站夏季延長最多？',
    '東海與南海的海溫增溫及海平面上升速率與全球平均相比如何？',
]

IRRELEVANT_QUESTIONS = [
    '推薦台南必吃的牛肉湯和在地美食',
    'Python 的 decorator 裝飾器要怎麼寫？',
    '今年 NBA 總冠軍賽的 MVP 是誰？',
    '日本東京五天四夜自由行行程怎麼排？',
    '紅燒牛肉麵的滷包與燉煮時間建議',
    '股票投資的本益比與殖利率怎麼計算？',
    '幼貓一天需要睡幾個小時才健康？',
    '木吉他初學者應該先練哪幾個基本和弦？',
]


def measure(questions: list[str]) -> list[tuple[str, float, str]]:
    rows = []
    for q in questions:
        hits = retrieve(q, chapter=None, k=5, max_distance=None)
        if not hits:
            rows.append((q, float('inf'), '(無結果)'))
        else:
            best = min(hits, key=lambda h: h['distance'])
            rows.append((q, float(best['distance']), best.get('title') or best.get('document', '')))
    return rows


def main() -> int:
    if not has_index():
        print('向量索引目前是空的，請先執行：python -m scripts.ingest')
        return 1

    print(f'=== RAG_MAX_DISTANCE 校準（Embedding 模型：{EMBEDDING}）===\n')

    rel_rows = measure(RELEVANT_QUESTIONS)
    irrel_rows = measure(IRRELEVANT_QUESTIONS)

    print('【相關問題（未過濾最小距離）】')
    for q, dist, title in rel_rows:
        print(f'  {dist:.4f}  | {q}  -> {title}')

    print('\n【無關問題（未過濾最小距離）】')
    for q, dist, title in irrel_rows:
        print(f'  {dist:.4f}  | {q}  -> {title}')

    rel_dists = [d for _, d, _ in rel_rows]
    irrel_dists = [d for _, d, _ in irrel_rows]
    rel_min, rel_max = min(rel_dists), max(rel_dists)
    irrel_min, irrel_max = min(irrel_dists), max(irrel_dists)

    print('\n=== 距離分布摘要 ===')
    print(f'相關問題最小距離範圍：{rel_min:.4f} ~ {rel_max:.4f}')
    print(f'無關問題最小距離範圍：{irrel_min:.4f} ~ {irrel_max:.4f}')

    if rel_max < irrel_min:
        gap_mid = (rel_max + irrel_min) / 2
        print(f'兩組距離未重疊（分離區間：{rel_max:.4f} ~ {irrel_min:.4f}）。')
        print(f'可參考於 .env 設定：RAG_MAX_DISTANCE={gap_mid:.4f}（請依實際提問微調）')
    else:
        print(
            f'警告：兩組距離出現重疊（相關最大 {rel_max:.4f} >= 無關最小 {irrel_min:.4f}），'
            '請勿硬選單一門檻值；建議先保留 RAG_MAX_DISTANCE 空白或調整切塊／Embedding 模型。'
        )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
