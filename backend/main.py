import logging
from typing import Literal
from fastapi import FastAPI, HTTPException
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    OpenAIError,
    PermissionDeniedError,
    RateLimitError,
)
from pydantic import BaseModel, Field
from rag.pipeline import ask
from visualizations.registry import catalog, render_asset

logger = logging.getLogger(__name__)
app = FastAPI(title='OceanClimate RAG', version='0.2.0')

class Turn(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    answer: str = Field(min_length=1, max_length=8000)

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    chapter: Literal['ch2', 'ch3', 'ch4', 'global'] | None = None
    history: list[Turn] = Field(default_factory=list, max_length=3)

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/api/chat')
def chat(q: Query):
    try:
        return ask(q.question, q.chapter, history=[t.model_dump() for t in q.history])
    except (AuthenticationError, PermissionDeniedError):
        logger.exception('OpenAI authentication/permission error in /api/chat')
        raise HTTPException(502, '模型服務驗證失敗，請檢查 API 金鑰與權限。')
    except RateLimitError:
        logger.exception('OpenAI rate limit error in /api/chat')
        raise HTTPException(429, '已超過模型服務速率或額度上限，請稍後再試。')
    except APITimeoutError:
        logger.exception('OpenAI timeout error in /api/chat')
        raise HTTPException(504, '模型服務逾時，請稍後再試。')
    except APIConnectionError:
        logger.exception('OpenAI connection error in /api/chat')
        raise HTTPException(502, '無法連線至模型服務，請檢查網路與 OPENAI_BASE_URL 設定。')
    except NotFoundError:
        logger.exception('OpenAI not found error in /api/chat')
        raise HTTPException(502, '找不到模型或端點，請檢查模型名稱與 OPENAI_BASE_URL 設定。')
    except BadRequestError:
        logger.exception('OpenAI bad request error in /api/chat')
        raise HTTPException(502, '請求被拒，請檢查金鑰、模型名稱與參數設定。')
    except OpenAIError:
        logger.exception('OpenAI error in /api/chat')
        raise HTTPException(502, '模型服務發生錯誤，請檢查 .env 設定。')

@app.get('/api/charts')
def charts():
    return [{k: v for k, v in m.items() if k != 'path'} for m in catalog().values()]

@app.get('/api/charts/{chart_id}')
def chart(chart_id: str):
    if chart_id not in catalog():
        raise HTTPException(404, 'Unknown chart')
    return render_asset(chart_id)
