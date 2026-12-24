from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from rag.pipeline import ask
from visualizations.registry import catalog, render_asset

app = FastAPI(title='OceanClimate RAG', version='0.2.0')

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    chapter: Literal['ch2', 'ch3', 'ch4', 'global'] | None = None

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/api/chat')
def chat(q: Query):
    return ask(q.question, q.chapter)

@app.get('/api/charts')
def charts():
    return [{k: v for k, v in m.items() if k != 'path'} for m in catalog().values()]

@app.get('/api/charts/{chart_id}')
def chart(chart_id: str):
    if chart_id not in catalog():
        raise HTTPException(404, 'Unknown chart')
    return render_asset(chart_id)
