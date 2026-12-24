from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
EMBEDDING = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')

def _parse_optional_float(name: str):
    raw = os.getenv(name, '').strip()
    if not raw:
        return None
    return float(raw)

MAX_DISTANCE = _parse_optional_float('RAG_MAX_DISTANCE')

def openai_client():
    from openai import OpenAI
    return OpenAI(timeout=30, max_retries=1)
