import json
import pytest
from rag.chunker import chunks
from rag.loader import load_documents
from visualizations import registry

def test_chunks():
    assert list(chunks('abcdefghij', 5, 2)) == ['abcde', 'defgh', 'ghij']

def test_drafts_excluded():
    docs = list(load_documents())
    assert all(not m.get('draft') for _, m in docs)
    assert all(m.get('chapter') in ('ch2', 'ch3', 'ch4', 'global') for _, m in docs)

def test_ch2_documents_and_charts_linked():
    docs = list(load_documents())
    ch2_docs = [m for _, m in docs if m.get('chapter') == 'ch2']
    assert len(ch2_docs) == 4
    cat = registry.catalog()
    for m in ch2_docs:
        assert m.get('chart_ids')
        for cid in m['chart_ids']:
            assert cid in cat

def test_catalog():
    assert isinstance(registry.catalog(), dict)

def test_d3_html_asset_loading(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'sample_d3'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'index.html').write_text('<div>D3 Test</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'sample_d3',
        'title': 'Sample D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'height': 480,
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    cat = registry.catalog()
    assert 'sample_d3' in cat
    payload = registry.render_asset('sample_d3')
    assert payload['id'] == 'sample_d3'
    assert payload['title'] == 'Sample D3'
    assert payload['format'] == 'd3-html'
    assert payload['height'] == 480
    assert 'D3 Test' in payload['html']
    with pytest.raises(ValueError, match='use render_asset'):
        registry.render('sample_d3')

def test_d3_html_default_height_and_draft_excluded(tmp_path, monkeypatch):
    active_dir = tmp_path / 'visualizations' / 'ch2' / 'active_d3'
    active_dir.mkdir(parents=True)
    (active_dir / 'index.html').write_text('<svg></svg>', encoding='utf-8')
    (active_dir / 'metadata.json').write_text(json.dumps({
        'id': 'active_d3',
        'title': 'Active D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
    }), encoding='utf-8')

    draft_dir = tmp_path / 'visualizations' / 'ch2' / 'draft_d3'
    draft_dir.mkdir(parents=True)
    (draft_dir / 'index.html').write_text('<svg></svg>', encoding='utf-8')
    (draft_dir / 'metadata.json').write_text(json.dumps({
        'id': 'draft_d3',
        'title': 'Draft D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'draft': True,
    }), encoding='utf-8')

    demo_dir = tmp_path / 'visualizations' / 'ch2' / 'demo_d3'
    demo_dir.mkdir(parents=True)
    (demo_dir / 'index.html').write_text('<svg></svg>', encoding='utf-8')
    (demo_dir / 'metadata.json').write_text(json.dumps({
        'id': 'demo_d3',
        'title': 'Demo D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'demo': True,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    cat = registry.catalog()
    assert list(cat.keys()) == ['active_d3']
    payload = registry.render_asset('active_d3')
    assert payload['height'] == registry.DEFAULT_D3_HEIGHT

def test_duplicate_chart_id_raises(tmp_path, monkeypatch):
    for name in ('chart_a', 'chart_b'):
        chart_dir = tmp_path / 'visualizations' / 'ch2' / name
        chart_dir.mkdir(parents=True)
        (chart_dir / 'index.html').write_text('<div></div>', encoding='utf-8')
        (chart_dir / 'metadata.json').write_text(json.dumps({
            'id': 'dup_id',
            'title': name,
            'chapter': 'ch2',
            'format': 'd3-html',
            'entrypoint': 'index.html',
        }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Duplicate chart id: dup_id'):
        registry.catalog()

def test_path_traversal_rejected(tmp_path, monkeypatch):
    parent_dir = tmp_path / 'visualizations' / 'ch2'
    chart_dir = parent_dir / 'bad_chart'
    chart_dir.mkdir(parents=True)
    (parent_dir / 'secret.html').write_text('<div>secret</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'bad_chart',
        'title': 'Bad Chart',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': '../secret.html',
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Invalid chart asset: bad_chart'):
        registry.catalog()

def test_unsupported_format_rejected(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'png_chart'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'plot.png').write_bytes(b'PNG')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'png_chart',
        'title': 'PNG Chart',
        'chapter': 'ch2',
        'format': 'png',
        'entrypoint': 'plot.png',
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Unsupported chart format'):
        registry.catalog()

def test_plotly_json_backward_compat(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'sample_plotly'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'figure.json').write_text(json.dumps({
        'data': [{'type': 'scatter', 'x': [2020, 2021], 'y': [25.1, 25.4]}],
        'layout': {'title': {'text': 'SST'}},
    }), encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'sample_plotly',
        'title': 'Sample Plotly',
        'chapter': 'ch2',
        'format': 'plotly-json',
        'entrypoint': 'figure.json',
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    fig = registry.render('sample_plotly')
    assert len(fig.data) == 1
    payload = registry.render_asset('sample_plotly')
    assert payload['id'] == 'sample_plotly'
    assert payload['title'] == 'Sample Plotly'
    assert payload['format'] == 'plotly-json'
    assert 'data' in payload['figure']

def test_backend_chart_endpoints(tmp_path, monkeypatch):
    from fastapi import HTTPException
    from backend import main as backend_main

    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'api_d3'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'index.html').write_text('<div>API D3</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'api_d3',
        'title': 'API D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'height': 600,
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    items = backend_main.charts()
    assert len(items) == 1
    assert items[0]['id'] == 'api_d3'
    assert 'path' not in items[0]

    payload = backend_main.chart('api_d3')
    assert payload['format'] == 'd3-html'
    assert payload['height'] == 600
    assert 'API D3' in payload['html']

    with pytest.raises(HTTPException) as exc_info:
        backend_main.chart('nonexistent_chart')
    assert exc_info.value.status_code == 404
