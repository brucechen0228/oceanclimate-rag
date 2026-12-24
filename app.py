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

for q, result in st.session_state.messages:
    with st.chat_message('user'):
        st.write(q)
    with st.chat_message('assistant'):
        try:
            show(result)
        except Exception as e:
            st.error(str(e))

if q := st.chat_input('詢問臺灣氣候變遷問題（第二、三、四章）'):
    with st.chat_message('user'):
        st.write(q)
    with st.chat_message('assistant'):
        try:
            with st.spinner('檢索與生成中'):
                r = requests.post(
                    base + '/api/chat',
                    json={'question': q, 'chapter': chapter},
                    timeout=120,
                )
                r.raise_for_status()
                result = r.json()
            st.session_state.messages.append((q, result))
            show(result)
        except Exception as e:
            st.error(f'請確認後端及 API 設定：{e}')
