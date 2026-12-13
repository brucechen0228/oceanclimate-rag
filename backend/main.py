from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field
from rag.pipeline import ask
from visualizations.registry import catalog,render
import json
app=FastAPI(title='OceanClimate RAG',version='0.1.0')
class Query(BaseModel):
    question:str=Field(min_length=1,max_length=4000)
    country:Literal['taiwan','maldives','netherlands','global']|None=None
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/api/chat')
def chat(q:Query): return ask(q.question,q.country)
@app.get('/api/charts')
def charts(): return [{k:v for k,v in m.items() if k!='path'} for m in catalog().values()]
@app.get('/api/charts/{chart_id}')
def chart(chart_id:str):
    from fastapi import HTTPException
    if chart_id not in catalog(): raise HTTPException(404,'Unknown chart')
    return json.loads(render(chart_id).to_json())
