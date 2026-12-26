import json
import os
import re
import plotly.io as pio
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title='OceanClimate RAG', layout='wide')
st.title('OceanClimate RAG')
st.caption('本系統僅依據《國家氣候變遷科學報告 2024》（第二～四章）知識庫生成回答，並附來源引用與互動圖表。')

base = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000')
CHAPTER_OPTIONS = {
    '全部章節 (all)': None,
    '第二章：臺灣氣候變遷分析 (ch2)': 'ch2',
    '第三章：臺灣未來氣候變遷推估 (ch3)': 'ch3',
    '第四章：臺灣氣候變遷衝擊 (ch4)': 'ch4',
    '跨章節／全球背景 (global)': 'global',
}

SAMPLE_QUESTIONS = {
    'ch2': [
        ('🌊 海平面與地層下陷', '臺灣沿海 19 個潮位站的海平面上升與地層下陷情形如何？西南沿海哪些站點最嚴重？'),
        ('🌡️ 臺灣海峽海溫與酸化', '臺灣海峽 1998–2012 年的暖化停滯與 2012 年後的變化為何？臺灣附近海域的海洋酸化速率是多少？'),
        ('📈 百年測站氣溫與溫差', '臺灣 6 個百年測站近 30 年與近 50 年的氣溫趨勢如何？為什麼多數測站的日夜溫差縮小？'),
        ('☀️ 夏長冬短季節變遷', '臺灣近 50 年夏長冬短有什麼變化？哪個測站夏季延長最多、冬季縮短最多？'),
    ],
    'ch3': [
        ('🌡️ 未來溫度與排放情境', '在不同 SSP 情境下，臺灣本世紀末會增溫多少？SSP1-2.6 和 SSP5-8.5 相差多少？'),
        ('🌧️ 極端降雨與重現期', '全球暖化 4℃ 時臺灣的極端降雨會如何變化？現今 50 年一遇的暴雨會變成幾年一遇？'),
        ('🌀 颱風未來推估', '未來影響臺灣的颱風數量與強度會怎麼變化？颱風帶來的降雨會增加還是減少？'),
        ('🌊 海平面上升推估', '本世紀末基隆和高雄的海平面在不同排放情境下預計上升多少？與全球平均相比如何？'),
    ],
    'ch4': [
        ('💧 豐枯水期與水資源', '全球暖化 4℃ 時，臺灣各區豐水期和枯水期的河川流量會如何變化？'),
        ('🏝️ 海平面上升溢淹', '全球暖化 2℃ 時，臺灣哪些縣市的海平面上升淹沒面積占比最高？'),
        ('🌾 作物減產與養殖災損', 'RCP8.5 情境下臺灣水稻和玉米產量會減少多少？2016 年寒害造成多少養殖漁業損失？'),
        ('🌲 高山森林棲地縮減', '到 2100 年，臺灣水青岡等高海拔森林的適生面積還剩多少？'),
    ],
}

selected_label = st.sidebar.selectbox('報告章節', list(CHAPTER_OPTIONS.keys()))
chapter = CHAPTER_OPTIONS[selected_label]

if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'pending_question' not in st.session_state:
    st.session_state.pending_question = None

if st.sidebar.button('清空對話', use_container_width=True):
    st.session_state.messages = []
    st.session_state.pending_question = None
    st.rerun()


@st.cache_data(ttl=30)
def fetch_charts(backend_url: str):
    try:
        r = requests.get(f'{backend_url}/api/charts', timeout=5)
        if r.ok:
            data = r.json()
            if isinstance(data, list):
                return data
    except requests.RequestException:
        pass
    return None


def is_meaningful_question(text: str) -> bool:
    cleaned = (text or '').strip()
    return len(re.findall(r'[\u4e00-\u9fffA-Za-z0-9]', cleaned)) >= 2


def get_sample_questions(current_chapter):
    if current_chapter is None:
        return [item for items in SAMPLE_QUESTIONS.values() for item in items]
    return SAMPLE_QUESTIONS.get(current_chapter, [])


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


def build_history(messages, current_chapter):
    turns = []
    for item in messages:
        if item.get('chapter') != current_chapter:
            continue
        res = item.get('result') or {}
        if not res.get('sources'):
            continue
        answer_text = (res.get('answer') or '')[:8000]
        question_text = (item.get('question') or '')[:4000]
        if question_text and answer_text:
            turns.append({'question': question_text, 'answer': answer_text})
    return turns[-3:]


# Sidebar: show currently indexed/registered charts for this chapter
st.sidebar.divider()
st.sidebar.subheader('目前可探索主題與圖表')
all_charts = fetch_charts(base)
if all_charts is None:
    st.sidebar.caption('尚未連線至後端 API，啟動 FastAPI 後將自動列出可用圖表。')
else:
    visible_charts = [
        c for c in all_charts
        if chapter is None or c.get('chapter') == chapter
    ]
    if visible_charts:
        for c in visible_charts:
            st.sidebar.markdown(f"- {c.get('title', c.get('id', ''))}")
    else:
        st.sidebar.info('此章節目前尚無已上線圖表，資料建置中；建議先切換至「第二章」或「全部章節」。')

samples = get_sample_questions(chapter)
if samples:
    with st.sidebar.expander('快速提問範例', expanded=False):
        for idx, (label, sample_q) in enumerate(samples):
            if st.button(label, key=f'sb_sample_{chapter}_{idx}', use_container_width=True, help=sample_q):
                st.session_state.pending_question = sample_q
                st.rerun()

# Main area welcome guidance when conversation is empty
if not st.session_state.messages and not st.session_state.pending_question:
    if samples:
        st.markdown('##### 快速開始：點選下方示範問題，或直接在底部輸入框自由提問')
        cols = st.columns(2)
        for idx, (label, sample_q) in enumerate(samples):
            with cols[idx % 2]:
                if st.button(f'{label}\n\n{sample_q}', key=f'main_sample_{chapter}_{idx}', use_container_width=True):
                    st.session_state.pending_question = sample_q
                    st.rerun()
        st.caption('提示：回答後可直接連續追問（例如「那南部呢？」「那冬天呢？」）；與報告無關的問題將自動攔截。')
    else:
        st.info('目前選擇的章節資料尚在建置中，您可先切換至「第二章：臺灣氣候變遷分析 (ch2)」或「全部章節 (all)」體驗完整問答與互動圖表。')

for item in st.session_state.messages:
    q_hist = item['question']
    result_hist = item['result']
    with st.chat_message('user'):
        st.write(q_hist)
    with st.chat_message('assistant'):
        try:
            show(result_hist)
        except Exception as e:
            st.error(str(e))

typed_q = st.chat_input('自由輸入臺灣氣候變遷問題，或點擊上方示範問題...')
pending_q = st.session_state.pending_question
if pending_q:
    st.session_state.pending_question = None

q = typed_q if typed_q is not None else pending_q
if q is not None:
    q = q.strip()
    if not is_meaningful_question(q):
        st.warning('請輸入完整的氣候相關問題（至少包含 2 個文字或數字），避免輸入純空白或符號。')
    else:
        history = build_history(st.session_state.messages, chapter)
        with st.chat_message('user'):
            st.write(q)
        with st.chat_message('assistant'):
            try:
                with st.spinner('檢索與生成中'):
                    r = requests.post(
                        base + '/api/chat',
                        json={'question': q, 'chapter': chapter, 'history': history},
                        timeout=270,
                    )
                if not r.ok:
                    detail = None
                    try:
                        data = r.json()
                        if isinstance(data, dict) and data.get('detail'):
                            detail = data['detail']
                    except ValueError:
                        detail = None
                    st.error(str(detail) if detail else f'後端服務發生錯誤（HTTP {r.status_code}），請稍後再試。')
                else:
                    result = r.json()
                    st.session_state.messages.append({'chapter': chapter, 'question': q, 'result': result})
                    show(result)
            except Exception as e:
                st.error(f'無法連線至後端服務，請確認後端是否已啟動：{e}')
