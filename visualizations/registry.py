import json
from pathlib import Path
from rag.config import ROOT

def catalog():
    result={}
    for p in sorted((ROOT/'visualizations').rglob('metadata.json')):
        m=json.loads(p.read_text(encoding='utf-8'))
        if m.get('demo') or m.get('draft'): continue
        key=m['id']
        if key in result: raise ValueError(f'Duplicate chart id: {key}')
        if m.get('format')!='plotly-json': raise ValueError(f'Unsupported chart: {key}')
        asset=(p.parent/m['entrypoint']).resolve()
        if not asset.is_relative_to(p.parent.resolve()) or not asset.is_file(): raise ValueError(f'Invalid chart asset: {key}')
        result[key]=dict(m,path=str(asset))
    return result

def render(chart_id):
    import plotly.io as pio
    return pio.read_json(catalog()[chart_id]['path'])
