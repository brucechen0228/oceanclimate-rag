from pathlib import Path
import os
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
EMBEDDING = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
