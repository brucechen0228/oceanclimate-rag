import json
from pathlib import Path
from rag.config import ROOT

SUPPORTED_FORMATS = ('plotly-json', 'd3-html')
DEFAULT_D3_HEIGHT = 560

def catalog():
    result = {}
    for p in sorted((ROOT / 'visualizations').rglob('metadata.json')):
        m = json.loads(p.read_text(encoding='utf-8'))
        if m.get('demo') or m.get('draft'):
            continue
        key = m['id']
        if key in result:
            raise ValueError(f'Duplicate chart id: {key}')
        fmt = m.get('format')
        if fmt not in SUPPORTED_FORMATS:
            raise ValueError(f'Unsupported chart format ({fmt}): {key}')
        asset = (p.parent / m['entrypoint']).resolve()
        if not asset.is_relative_to(p.parent.resolve()) or not asset.is_file():
            raise ValueError(f'Invalid chart asset: {key}')
        result[key] = dict(m, path=str(asset))
    return result

def render(chart_id):
    """向下相容：僅用於 plotly-json 圖表，回傳 Plotly Figure 物件。"""
    import plotly.io as pio
    meta = catalog()[chart_id]
    if meta['format'] != 'plotly-json':
        raise ValueError(f'Chart {chart_id} is {meta["format"]}, use render_asset() instead')
    return pio.read_json(meta['path'])

def render_asset(chart_id):
    """統一回傳給 FastAPI 的圖表酬載（支援 plotly-json 與 d3-html）。"""
    meta = catalog()[chart_id]
    fmt = meta['format']
    path = Path(meta['path'])
    if fmt == 'plotly-json':
        import plotly.io as pio
        fig = pio.read_json(str(path))
        return {
            'id': chart_id,
            'title': meta.get('title', chart_id),
            'format': 'plotly-json',
            'figure': json.loads(fig.to_json()),
        }
    if fmt == 'd3-html':
        return {
            'id': chart_id,
            'title': meta.get('title', chart_id),
            'format': 'd3-html',
            'height': int(meta.get('height', DEFAULT_D3_HEIGHT)),
            'html': path.read_text(encoding='utf-8'),
        }
    raise ValueError(f'Unsupported chart format ({fmt}): {chart_id}')
