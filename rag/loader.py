import re
import yaml
from .config import ROOT

def load_documents():
    for p in sorted((ROOT/'knowledge').rglob('*')):
        if p.suffix.lower() not in ('.md', '.pdf'): continue
        meta = {'document': str(p.relative_to(ROOT)), 'country': p.relative_to(ROOT/'knowledge').parts[0], 'title': p.stem}
        if p.suffix.lower() == '.md':
            body = p.read_text(encoding='utf-8')
            match = re.match(r'^---\s*\n(.*?)\n---\s*\n', body, re.S)
            if match:
                m = yaml.safe_load(match[1]) or {}
                if not isinstance(m, dict): raise ValueError(f'Invalid metadata: {p}')
                if m.get('draft') or m.get('demo'): continue
                for k in ('title','source','source_url','year','topics','chart_ids'):
                    if k in m: meta[k] = m[k]
                body = body[match.end():]
            yield body, meta
        else:
            from pypdf import PdfReader
            for i,page in enumerate(PdfReader(p).pages,1):
                yield page.extract_text() or '', dict(meta,page=i)
