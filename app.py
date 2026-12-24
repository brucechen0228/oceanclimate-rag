import os
import json
import requests
import streamlit as st
import streamlit.components.v1 as components
import plotly.io as pio

st.set_page_config(page_title='OceanClimate RAG', layout='wide')
st.title('OceanClimate RAG')
base = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000')
CHAPTER_OPTIONS = {
    '全部章節 (all)': None,
    '第二章：臺灣氣候變遷分析 (ch2)': 'ch2',
    '第三章：臺灣未來氣候變遷推估 (ch3)': 'ch3',
    '第四章：臺灣氣候變遷衝擊 (ch4)': 'ch4',
    '跨章節／全球背景 (global)': 'global',
}
selected_label = st.sidebar.selectbox('報告章節', list(CHAPTER_OPTIONS.keys()))
chapter = CHAPTER_OPTIONS[selected_label]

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

if q := st.chat_input('詢問臺灣氣候變遷問題（第二、三、四章）'):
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
