import os
import requests
import streamlit as st
import plotly.io as pio
import json
st.set_page_config(page_title='OceanClimate RAG',layout='wide')
st.title('OceanClimate RAG')
base=os.getenv('BACKEND_URL','http://127.0.0.1:8000')
country=st.sidebar.selectbox('國家',['all','taiwan','maldives','netherlands','global'])
if 'messages' not in st.session_state: st.session_state.messages=[]
def show(result):
    st.markdown(result['answer'])
    with st.expander('檢索來源'):
        for s in result['sources']:
            st.write(s['id'],s['document'],s.get('page',''),s.get('source_url',''))
            st.text(s['text'])
    for cid in result['chart_ids']:
        r=requests.get(f'{base}/api/charts/{cid}',timeout=30); r.raise_for_status()
        st.plotly_chart(pio.from_json(json.dumps(r.json())),use_container_width=True)
for q,result in st.session_state.messages:
    with st.chat_message('user'): st.write(q)
    with st.chat_message('assistant'):
        try: show(result)
        except Exception as e: st.error(str(e))
if q:=st.chat_input('詢問海洋氣候問題'):
    with st.chat_message('user'): st.write(q)
    with st.chat_message('assistant'):
        try:
            with st.spinner('檢索與生成中'):
                r=requests.post(base+'/api/chat',json={'question':q,'country':None if country=='all' else country},timeout=120); r.raise_for_status(); result=r.json()
            st.session_state.messages.append((q,result)); show(result)
        except Exception as e: st.error(f'請確認後端及 API 設定：{e}')
